"""Fine-tune VoxCPM2 with a LoRA adapter on an Apple Silicon Mac. See TRAINING.md.

  python training/train_mac.py data.jsonl --name my-voice --steps 600

One line of data.jsonl: {"audio": "/path/a.wav", "text": "What is said.", "speaker": "anna", "test": false}
Another recording of the same speaker is used as the reference voice, so give every speaker at least two.
"""
import argparse, collections, gc, hashlib, json, math, os, random, time
from pathlib import Path

os.environ.setdefault("PYTORCH_MPS_HIGH_WATERMARK_RATIO", "0.0")
os.environ["VOXCPM_MPS_DTYPE"] = "bfloat16"  # training only; speech generation needs float32
import librosa
import torch
import torch.nn.functional as F
from huggingface_hub import snapshot_download
from safetensors.torch import save_file
from torch.utils.checkpoint import checkpoint
from voxcpm.model.voxcpm2 import LoRAConfig, VoxCPM2Model
from voxcpm.modules.layers.lora import LoRALinear

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("data", type=Path)
p.add_argument("--name", required=True)
p.add_argument("--steps", type=int, default=600)
p.add_argument("--batch", type=int, default=16, help="recordings per step")
p.add_argument("--micro", type=int, default=4, help="recordings on the GPU at once; lower it if memory runs out")
p.add_argument("--lr", type=float, default=1e-4)
p.add_argument("--warmup", type=int, default=60)
p.add_argument("--rank", type=int, default=32)
p.add_argument("--reference", type=float, default=0.75, help="how often a reference voice is given")
p.add_argument("--save-every", type=int, default=100)
p.add_argument("--seed", type=int, default=7)
a = p.parse_args()
random.seed(a.seed)
torch.manual_seed(a.seed)
OUT = Path("trained") / a.name
CACHE = Path("trained/latents")
OUT.mkdir(parents=True, exist_ok=True)
CACHE.mkdir(parents=True, exist_ok=True)
DEVICE, HALF = torch.device("mps"), torch.bfloat16

# PyTorch 2.9.1 on Apple GPUs: 16-bit attention with is_causal=True is wrong (36-55 % error) when gradients are off.
# It does not touch the training steps, but it makes every test loss meaningless. An explicit mask avoids it.
_attention = F.scaled_dot_product_attention


def attention(q, k, v, attn_mask=None, dropout_p=0.0, is_causal=False, **kw):
    if is_causal:
        attn_mask = torch.ones(q.shape[-2], k.shape[-2], dtype=torch.bool, device=q.device).tril()
    return _attention(q, k, v, attn_mask=attn_mask, dropout_p=dropout_p, is_causal=False, **kw)


F.scaled_dot_product_attention = attention


def lora_forward(self, x):  # frozen weights in bf16, trained part in float32
    return F.linear(x, self.weight, self.bias) + (F.linear(F.linear(x.float(), self.lora_A), self.lora_B) * self.scaling.float()).to(x.dtype)


LoRALinear.forward = lora_forward
folder = os.environ.get("MERTVOX_MODEL") or snapshot_download("mertturedu/mertvox", allow_patterns=["base/*"])
m = VoxCPM2Model.from_local(str(Path(folder) / "base"), optimize=False, training=True, device="mps",
                            lora_config=LoRAConfig(enable_lm=True, enable_dit=True, r=a.rank, alpha=a.rank))
m.base_lm.kv_cache = m.residual_lm.kv_cache = None
tokenizer = m.text_tokenizer
vae = m.audio_vae.to(DEVICE).float()
del m.audio_vae
for n, q in m.named_parameters():
    q.data = q.data.to(DEVICE, torch.float32 if "lora_" in n else HALF)
    q.requires_grad = "lora_" in n
for n, b in m.named_buffers():
    b.data = b.data.to(DEVICE, HALF if b.is_floating_point() and "rope" not in n and "scaling" not in n else b.dtype)
PATCH, RATE = m.config.patch_size, vae.sample_rate
HOP = PATCH * vae.hop_length


@torch.no_grad()
def latent(path):
    info = os.stat(path)
    file = CACHE / (hashlib.sha1(f"{path}|{info.st_size}|{int(info.st_mtime)}".encode()).hexdigest()[:20] + ".pt")
    if file.exists():
        return torch.load(file, weights_only=True)
    w = torch.from_numpy(librosa.load(path, sr=RATE, mono=True)[0])
    w = F.pad(w, (0, -len(w) % HOP))
    z = vae.encode(w[None, None].to(DEVICE), RATE).transpose(1, 2)[0].cpu().half()
    z = z.view(-1, PATCH, z.shape[-1]).clone()
    torch.save(z, file)
    return z


rows = [json.loads(x) for x in a.data.read_text(encoding="utf-8").splitlines() if x.strip()]
for r in rows:
    r["z"], r["t"] = latent(r["audio"]), tokenizer(r["text"])
vae.to("cpu")
gc.collect()
torch.mps.empty_cache()
train, test = [r for r in rows if not r.get("test")], [r for r in rows if r.get("test")]
speakers = collections.defaultdict(list)
for r in train:
    speakers[r["speaker"]].append(r)
print(f"training: {len(train)} recordings, {sum(len(r['z']) for r in train) * HOP / RATE / 3600:.2f} h, {len(speakers)} speakers; test: {len(test)}", flush=True)


def sequence(row, ref):  # [103 reference 104 text 101 target 102], as in VoxCPM2
    d, n, nr = row["z"].shape[-1], len(row["z"]), len(ref) if ref is not None else 0
    start = nr + 2 if nr else 0
    s = start + len(row["t"])
    total = s + n + 2
    text, audio = torch.zeros(total, dtype=torch.long), torch.zeros(total, PATCH, d)
    text_mask, audio_mask, loss_mask = torch.ones(total), torch.zeros(total), torch.zeros(total)
    label = torch.zeros(total, dtype=torch.long)
    if nr:
        text[0], text[nr + 1] = 103, 104
        audio[1:nr + 1], text_mask[1:nr + 1], audio_mask[1:nr + 1] = ref.float(), 0, 1
    text[start:s], text[s], text[-1] = torch.tensor(row["t"]), 101, 102
    audio[s + 1:s + 1 + n], text_mask[s + 1:s + 1 + n], audio_mask[s + 1:s + 1 + n] = row["z"].float(), 0, 1
    loss_mask[s + 1:s + 1 + n], label[-2] = 1, 1
    return text, text_mask, audio, audio_mask, loss_mask, label


def reference(row, rng):
    others = [x for x in speakers[row["speaker"]] if x is not row and x["text"] != row["text"]]
    if not others or rng.random() > a.reference:
        return None
    z, limit = rng.choice(others)["z"], int(8 * RATE / HOP)
    if len(z) > limit:
        b = rng.randrange(len(z) - limit)
        z = z[b:b + limit]
    return z


for lm in (m.base_lm, m.residual_lm, m.feat_encoder.encoder, m.feat_decoder.estimator.decoder):  # trade time for memory
    for layer in lm.layers:
        layer.forward = (lambda f: lambda *x: checkpoint(f, *x, use_reentrant=False))(layer.forward)


def loss(items, progress=0.0):  # same as VoxCPM2Model.forward, but skips positions that do not count
    size = max(len(x[0]) for x in items)
    text, tm, audio, am, lm_, label = (torch.stack([F.pad(x[i], (0, 0) * (x[i].dim() - 1) + (0, size - len(x[i]))) for x in items]).to(DEVICE) for i in range(6))
    audio, sound, target = audio.to(HALF), am.bool(), lm_.bool()
    tm, am = tm.to(HALF)[..., None], am.to(HALF)[..., None]
    c = m.config.lm_config
    fe = torch.zeros(*text.shape, c.hidden_size, device=DEVICE, dtype=HALF)
    fe = fe.index_put((sound,), m.enc_to_lm_proj(m.feat_encoder(audio[sound][None])[0]))
    e = tm * m.base_lm.embed_tokens(text) * (c.scale_emb if c.use_mup else 1.0) + am * fe
    h = m.base_lm(inputs_embeds=e, is_causal=True)[0].to(HALF)
    h = m.fsq_layer(h) * am + h * tm
    shift = lambda x: torch.cat((torch.zeros_like(x[:, :1]), x[:, :-1]), 1)
    left = shift(h)
    right = shift(m.residual_lm(inputs_embeds=m.fusion_concat_proj(torch.cat((h, am * fe), -1)), is_causal=True)[0].to(HALF))
    mu = torch.cat((m.lm_to_dit_proj(left[target]), m.res_to_dit_proj(right[target])), -1)
    goal, before = audio[target].transpose(1, 2).contiguous(), shift(audio)[target].transpose(1, 2).contiguous()
    # The mask stays in float32: with a 16-bit mask the loss is rounded to steps of 0.004, which hides slow progress.
    speech = m.feat_decoder.compute_loss(goal, mu, cond=before, tgt_mask=torch.ones(len(goal), 1, PATCH, device=DEVICE), progress=progress)
    return speech, F.cross_entropy(m.stop_head(m.stop_actn(m.stop_proj(left[target]))).float(), label[target])


def evaluate():  # same recordings, references and noise every time, so the steps can be compared
    if not test:
        return None
    state = torch.get_rng_state(), torch.mps.get_rng_state()
    rng = random.Random(1)
    torch.manual_seed(1)
    torch.mps.manual_seed(1)
    m.eval()
    with torch.no_grad():
        values = [float(loss([sequence(r, reference(r, rng)) for r in test[i:i + a.micro]])[0]) for i in range(0, len(test), a.micro)]
    m.train()
    torch.set_rng_state(state[0])
    torch.mps.set_rng_state(state[1])
    return round(sum(values) / len(values), 5)


weights = [q for q in m.parameters() if q.requires_grad]
optimizer = torch.optim.AdamW(weights, lr=a.lr, weight_decay=0.01)
rng, started = random.Random(a.seed), time.time()
m.train()
print("step 0 test loss", evaluate(), flush=True)
for step in range(a.steps):
    cosine = 0.5 * (1 + math.cos(math.pi * max(0, step - a.warmup) / max(1, a.steps - a.warmup)))
    for g in optimizer.param_groups:
        g["lr"] = a.lr * min(1, (step + 1) / a.warmup) * (cosine * 0.95 + 0.05)
    batch, total = sorted(rng.choices(train, k=a.batch), key=lambda r: len(r["z"])), 0.0
    parts = math.ceil(a.batch / a.micro)
    for i in range(0, a.batch, a.micro):
        speech, stop = loss([sequence(r, reference(r, rng)) for r in batch[i:i + a.micro]], step / a.steps)
        ((speech + stop) / parts).backward()
        total += float(speech.detach()) / parts
    if torch.isfinite(torch.nn.utils.clip_grad_norm_(weights, 1.0)):
        optimizer.step()
    optimizer.zero_grad(set_to_none=True)
    done = step + 1
    if done % 10 == 0 or done == 1:
        print(f"step {done} loss {total:.4f} {(time.time() - started) / done:.1f} s/step", flush=True)
    if done % a.save_every == 0 or done == a.steps:
        file = OUT / f"step-{done}.safetensors"
        save_file({n: q.detach().cpu().clone() for n, q in m.named_parameters() if "lora_" in n}, str(file))
        print(f"saved {file}, test loss {evaluate()}", flush=True)
