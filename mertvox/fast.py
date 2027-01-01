"""VoxCPM2 written again for speed: the same weights and the same calculations as the voxcpm package, with fewer and cheaper steps.

What is different: attention looks only at the filled part of the cache, the voice and the text are prepared once for all takes,
several takes run side by side, and on Apple GPUs small Metal programs replace about 30 operations per layer.
The sound decoder and the tokenizer still come from voxcpm.
"""
import json
import math
import sys
from functools import partial
from pathlib import Path

import torch
import torch.nn.functional as F
from safetensors import safe_open
from voxcpm.modules.audiovae import AudioVAEConfigV2, AudioVAEV2
from voxcpm.modules.audiovae.audio_vae_v2 import CausalTransposeConv1d, Snake1d, StreamingVAEDecoder

HEADS, GROUPS, SIZE = 16, 2, 128  # attention heads, heads of keys and of values, numbers per head: the same in all four networks
SHARE = HEADS // GROUPS
REF, REF_END, AUDIO = 103, 104, 101  # special tokens: start and end of the reference voice, start of the speech

METAL = """
#include <metal_stdlib>
using namespace metal;

// Rotary position code for the queries and keys, in place. x: [rows, 20 heads, 128]; the last two heads are values and stay.
kernel void rotate(device TYPE* x, constant float* cosine, constant float* sine, constant long& length, uint3 at [[thread_position_in_grid]]) {
    device TYPE* a = x + (at.z * 20 + at.y) * 128 + at.x;
    const ulong p = (at.z % length) * 128 + at.x;
    const float first = a[0], second = a[64];
    a[0] = TYPE(first * cosine[p] - second * sine[p]);
    a[64] = TYPE(second * cosine[p] + first * sine[p]);
}

// Attention of one query head per thread group, without copying or repeating the keys.
// size: queries per row, keys, distance between keys, distance between batches, position of the first query (-1: sees all keys)
kernel void attend(device const TYPE* x, device const TYPE* keys, device TYPE* out, constant long* size,
                   uint3 group [[threadgroup_position_in_grid]], uint lane [[thread_index_in_simdgroup]],
                   uint part [[simdgroup_index_in_threadgroup]], uint parts [[simdgroups_per_threadgroup]]) {
    const ulong head = group.y, row = group.z;
    const float4 query = float4(((device const TYPE4*)(x + (row * 20 + head) * 128))[lane]) * 0.08838834764831845f;  // 1 / sqrt(128)
    device const TYPE* key = keys + (row / size[0]) * size[3] + (head / 8) * 128;
    const ulong last = size[4] < 0 ? size[1] : size[4] + row % size[0] + 1;
    float best = -INFINITY, total = 0;
    float4 sum = 0;
    for (ulong i = part; i < last; i += parts) {
        device const TYPE4* k = (device const TYPE4*)(key + i * size[2]);
        const float score = simd_sum(dot(query, float4(k[lane])));
        const float most = max(best, score), keep = exp(best - most), weight = exp(score - most);
        sum = sum * keep + weight * float4(k[lane + 64]);  // the values are two heads behind the keys
        total = total * keep + weight;
        best = most;
    }
    threadgroup float bests[32], totals[32];
    threadgroup float4 sums[32 * 32];
    bests[part] = best;
    totals[part] = total;
    sums[part * 32 + lane] = sum;
    threadgroup_barrier(mem_flags::mem_threadgroup);
    if (part > 0) return;
    for (uint i = 1; i < parts; i++) best = max(best, bests[i]);
    total = 0;
    sum = 0;
    for (uint i = 0; i < parts; i++) {
        const float share = exp(bests[i] - best);
        total += totals[i] * share;
        sum += sums[i * 32 + lane] * share;
    }
    ((device TYPE4*)(out + (row * 16 + head) * 128))[lane] = TYPE4(sum / total);
}

// silu(first half) * second half
kernel void gate(device const TYPE* x, device TYPE* out, constant long& width, uint2 at [[thread_position_in_grid]]) {
    device const TYPE* a = x + at.y * 2 * width + at.x;
    const float v = a[0];
    out[at.y * width + at.x] = TYPE(v / (1 + exp(-v)) * float(a[width]));
}

// The bend of the sound decoder: x + sin(a * x)^2 / a, one a per channel. x: [1, channels, length]
kernel void snake(device const float* x, device const float* bend, device float* out, constant long& length, uint2 at [[thread_position_in_grid]]) {
    const ulong i = at.y * length + at.x;
    const float wave = precise::sin(bend[at.y] * x[i]);
    out[i] = x[i] + wave * wave / (bend[at.y] + 1e-9f);
}
"""


class TorchMath:
    """The steps of a layer in plain PyTorch, for NVIDIA GPUs and the processor. A subclass may store matrices in its own way with `pack`."""

    def pack(self, weight, bias=None):
        return weight, bias

    def linear(self, x, packed):
        return F.linear(x, *packed)

    def rotate(self, x, cosine, sine):
        turning, values = x[:, :, :HEADS + GROUPS].float(), x[:, :, HEADS + GROUPS:]
        a, b = turning.chunk(2, dim=-1)
        turned = turning * cosine[:, None] + torch.cat((-b, a), dim=-1) * sine[:, None]
        return torch.cat((turned.to(x.dtype), values), dim=2)

    def attend(self, x, keys, first=-1):
        batch, length = x.shape[:2]
        query, keys = x[:, :, :HEADS].transpose(1, 2), keys.transpose(1, 2)
        key, value = (part.repeat_interleave(SHARE, dim=1) for part in (keys[:, :GROUPS], keys[:, GROUPS:]))
        mask = None
        if first >= 0 and length > 1:  # never is_causal=True: it is wrong in 16 bits on Apple GPUs, see LESSONS.md
            mask = torch.ones(length, key.shape[2], dtype=torch.bool, device=x.device).tril(first)
        out = F.scaled_dot_product_attention(query, key, value, attn_mask=mask)
        return out.transpose(1, 2).reshape(batch, length, HEADS * SIZE)

    def gate(self, x):
        a, b = x.chunk(2, dim=-1)
        return F.silu(a) * b



class MetalMath(TorchMath):
    """The same with the programs above, for Apple GPUs."""

    def __init__(self, dtype):
        kind = {torch.float32: "float", torch.float16: "half", torch.bfloat16: "bfloat"}[dtype]
        self.code = torch.mps.compile_shader(METAL.replace("TYPE", kind))

    def rotate(self, x, cosine, sine):
        self.code.rotate(x, cosine, sine, x.shape[1], threads=(SIZE // 2, HEADS + GROUPS, x.shape[0] * x.shape[1]))
        return x

    def attend(self, x, keys, first=-1):
        batch, length = x.shape[:2]
        out = x.new_empty(batch, length, HEADS * SIZE)
        parts = 32 * min(self.code.attend.max_threads_per_threadgroup // 32, 32, max(4, keys.shape[1] // 8))
        self.code.attend(x, keys, out, [length, keys.shape[1], keys.stride(1), keys.stride(0), first],
                         threads=(parts, HEADS, batch * length), group_size=(parts, 1, 1))
        return out

    def gate(self, x):
        width = x.shape[-1] // 2
        out = x.new_empty(*x.shape[:-1], width)
        self.code.gate(x, out, width, threads=(width, out.numel() // width))
        return out

    def snake(self, x, bend):
        out = torch.empty_like(x)
        self.code.snake(x.contiguous(), bend, out, x.shape[2], threads=(x.shape[2], x.shape[1]))
        return out


class Layers:
    """One of the four transformers. The matrices that share an input are stored as one (queries, keys, values; the two of the gate)."""

    def __init__(self, take, name, count, math, rope=None):
        self.math, self.rope, self.layers = math, rope, []
        for i in range(count):
            part = f"{name}.layers.{i}."
            self.layers.append((take(part + "input_layernorm.weight"), math.pack(take(*(f"{part}self_attn.{n}_proj.weight" for n in "qkv"))),
                                math.pack(take(part + "self_attn.o_proj.weight")), take(part + "post_attention_layernorm.weight"),
                                math.pack(take(part + "mlp.gate_proj.weight", part + "mlp.up_proj.weight")),
                                math.pack(take(part + "mlp.down_proj.weight"))))
        self.norm = take(name + ".norm.weight")

    def __call__(self, x, caches=None, first=-1, keep=None):
        """caches: one [batch, tokens, 4, 128] per layer, filled up to `first`; x is added there and sees only what came before.
        keep: the part of the tokens that is needed at the end."""
        linear = self.math.linear
        batch, length = x.shape[:2]
        end = first + length
        for i, (norm1, qkv, o, norm2, gates, down) in enumerate(self.layers):
            y = linear(F.rms_norm(x, norm1.shape, norm1, 1e-5), qkv).view(batch, length, -1, SIZE)
            if self.rope:
                start = max(first, 0)
                y = self.math.rotate(y, *(table[start:start + length] for table in self.rope))
            keys = y[:, :, HEADS:]
            if caches is not None:
                caches[i][:, first:end] = keys
                keys = caches[i][:, :end]
            x = x + linear(self.math.attend(y, keys, first), o)
            if keep and i == len(self.layers) - 1:
                x = x[:, keep].contiguous()
            x = x + linear(self.math.gate(linear(F.rms_norm(x, norm2.shape, norm2, 1e-5), gates)), down)
        return F.rms_norm(x, self.norm.shape, self.norm, 1e-5)


class Away:
    """A network in the main memory, worked out by the processor while the others are on the graphics card."""

    def __init__(self, inner):
        self.inner, self.layers = inner, inner.layers

    def __call__(self, x, caches, first):
        return self.inner(x.to("cpu", torch.float32), caches, first).to(x.device, x.dtype)


def compiled(network):
    """torch.compile with a way back: if it fails, say so and go on without it. NOT TESTED on an NVIDIA GPU yet.
    The first reading takes longer, and so does the first one with another number of takes."""
    quick = torch.compile(network)

    def run(*args, **options):
        nonlocal quick
        if quick:
            try:
                return quick(*args, **options)
            except Exception as error:
                print(f"torch.compile does not work here, going on without it: {error}", file=sys.stderr)
                quick = None
        return network(*args, **options)

    return run


class FastDecoder(StreamingVAEDecoder):
    """The step-by-step sound decoder of voxcpm, with its upsampling written as a matrix product: each step makes two pieces of sound,
    and the second one overlaps with the first one of the next step."""

    def _patch_transpose_conv(self, mod, ctx, trim):
        def forward(x):
            batch, _, length = x.shape
            pieces = F.linear(x.transpose(1, 2), mod.weight).view(batch, length, mod.out_channels, 2, mod.stride[0])
            tail = self._states.get(id(mod), torch.zeros_like(pieces[:, :1, :, 1]))
            self._states[id(mod)] = pieces[:, -1:, :, 1].clone()
            out = pieces[:, :, :, 0] + torch.cat((tail, pieces[:, :-1, :, 1]), dim=1)
            return out.transpose(1, 2).reshape(batch, mod.out_channels, -1) + mod.bias[:, None]

        self._originals.append((mod, mod.forward))
        mod.forward = forward


def faster_sound(sound, math):
    """Prepare the sound model of voxcpm for FastDecoder. Afterwards its own decode() does not work any more."""
    for part in sound.modules():
        if hasattr(part, "weight_g"):  # otherwise the weights are calculated again for every use and kept twice
            torch.nn.utils.remove_weight_norm(part)
        if isinstance(part, CausalTransposeConv1d):
            part.weight = torch.nn.Parameter(part.weight.flatten(1).T.contiguous(), requires_grad=False)
    if isinstance(math, MetalMath):
        for part in sound.decoder.modules():
            if isinstance(part, Snake1d):
                part.forward = partial(math.snake, bend=part.alpha)


def sound_in_pieces(sound, x, size=50):
    """[1, 64, n] -> sound on the processor, 2 seconds at a time to save memory."""
    with FastDecoder(sound) as decoder:
        return torch.cat([decoder.decode_chunk(part)[0, 0].cpu() for part in x.split(size, dim=2)])


class FastVoxCPM2:
    def __init__(self, base, adapters=(), device=None, dtype=None, cache=1024, math=None, away=None, compile=False, progress=None):
        """progress: a function (bytes so far, bytes in total), called while the weights are loaded.
        away: for graphics cards with little memory, see cpu.py. The math of the processor; the large language model then stays in
        the main memory."""
        from transformers import LlamaTokenizerFast
        from voxcpm.model.utils import mask_multichar_chinese_tokens, resolve_runtime_device

        base = Path(base)
        config = json.loads((base / "config.json").read_text(encoding="utf-8"))
        self.device = resolve_runtime_device(device, "cuda")
        self.apple = self.device == "mps"
        self.dtype = dtype or (torch.float32 if self.device == "cpu" else torch.float16)
        self.cache, self.away = cache, away
        self.tokens = mask_multichar_chinese_tokens(LlamaTokenizerFast.from_pretrained(str(base)))
        self.math = math or (MetalMath(self.dtype) if self.apple else TorchMath())
        with torch.inference_mode():
            self._load(base, adapters, config, progress or (lambda done, total: None))
            self._load_sound(base, config["audio_vae_config"])
        if compile:  # most of the small steps are in the solver
            self.solver = compiled(self.solver)
        cuda = self.device.startswith("cuda")
        self.answers = torch.zeros(2, 64, dtype=torch.long, pin_memory=cuda)  # kept for good: the GPU may still write here after a reading has ended
        self.caches, self.prompt, self.voices, self.times = None, None, {}, {}

    def _load(self, base, adapters, config, progress):
        """Add the adapters, join matrices and change the number type on the processor, then send each matrix to the device once.
        Steps in between on the GPU would leave unused memory behind."""
        added = [safe_open(str(file), "pt") for file in adapters]
        names = [set(file.keys()) for file in added]
        total, done = (base / "model.safetensors").stat().st_size, 0
        with safe_open(str(base / "model.safetensors"), "pt") as file:
            def one(name):
                nonlocal done
                weight = file.get_tensor(name)
                done += weight.nbytes
                progress(min(done, total), total)
                for adapter, known in zip(added, names):
                    if name[:-7] + ".lora_A" in known:
                        known -= {name[:-7] + ".lora_A", name[:-7] + ".lora_B"}
                        a, b = (adapter.get_tensor(name[:-7] + end).float() for end in (".lora_A", ".lora_B"))
                        weight = weight.float() + b @ a
                return weight

            def take(*names):
                home, kind = self._home(names[0].startswith("base_lm."))
                return torch.cat([one(name).to(kind) for name in names]).to(home)

            def linear(name):
                return take(name + ".weight"), take(name + ".bias")

            lm, rope = config["lm_config"], self._rope(config["lm_config"])
            self.embedding = file.get_tensor("base_lm.embed_tokens.weight").clone()  # main memory: needed once per text. A copy, so that the file is closed
            self.base = Layers(take, "base_lm", lm["num_hidden_layers"], self.away or self.math, [table.to(self._home(True)[0]) for table in rope])
            if self.away:
                self.base = Away(self.base)
            self.residual = Layers(take, "residual_lm", config["residual_lm_num_layers"], self.math, None if config["residual_lm_no_rope"] else rope)
            self.encoder = Layers(take, "feat_encoder.encoder", config["encoder_config"]["num_layers"], self.math, rope)
            self.solver = Layers(take, "feat_decoder.estimator.decoder", config["dit_config"]["num_layers"], self.math, rope)
            self.special = take("feat_encoder.special_token")[0]
            part = "feat_decoder.estimator."
            self.w = {name.replace(part, "solver."): linear(name) for name in (
                "feat_encoder.in_proj", "enc_to_lm_proj", "lm_to_dit_proj", "res_to_dit_proj", "fusion_concat_proj", "fsq_layer.in_proj",
                "fsq_layer.out_proj", "stop_proj", *(part + n for n in ("in_proj", "cond_proj", "out_proj", "time_mlp.linear_1",
                "time_mlp.linear_2", "delta_time_mlp.linear_1", "delta_time_mlp.linear_2")))}
            self.w["stop_head"] = take("stop_head.weight"), None
        if any(names):
            raise ValueError(f"an adapter does not fit VoxCPM2; unknown part: {min(set().union(*names))}")
        self.scale = config["scalar_quantization_scale"]

    def _home(self, large):
        """Place and number type of a weight; `large`: it belongs to the large language model."""
        return ("cpu", torch.float32) if large and self.away else (self.device, self.dtype)

    def _rope(self, lm):
        scaling = lm["rope_scaling"]
        turns = 1.0 / (lm["rope_theta"] ** (torch.arange(0, SIZE, 2).float() / SIZE)) / torch.tensor(scaling["short_factor"])
        angles = torch.outer(torch.arange(self.cache).float(), turns).repeat(1, 2)
        return angles.cos().to(self.device), angles.sin().to(self.device)

    def _load_sound(self, base, config):
        with torch.device("meta"):  # no random start values
            sound = AudioVAEV2(AudioVAEConfigV2(**config))
        weights = torch.load(base / "audiovae.pth", map_location="cpu", weights_only=True, mmap=True)
        sound.load_state_dict(weights.get("state_dict", weights), assign=True)
        faster_sound(sound.to(self.device).eval(), self.math)
        self.sound, self.sample_rate = sound, sound.out_sample_rate

    def _w(self, name, x):
        return F.linear(x, *self.w[name])

    def _encode(self, patches):
        """[n, 4, 64] patches of sound -> [n, 2048] inputs of the language model"""
        x = torch.cat((self.special.expand(len(patches), 1, -1), self._w("feat_encoder.in_proj", patches)), dim=1)
        return self._w("enc_to_lm_proj", self.encoder(x, keep=slice(0, 1))[:, 0])

    def _round(self, x):
        return self._w("fsq_layer.out_proj", torch.round(torch.tanh(self._w("fsq_layer.in_proj", x)) * self.scale) / self.scale)

    def voice(self, path):
        """Patches of a reference recording; the last ones are remembered."""
        import librosa

        path = Path(path).resolve()
        key = path, path.stat().st_mtime_ns
        if key not in self.voices:
            wave = torch.from_numpy(librosa.load(str(path), sr=self.sound.sample_rate, mono=True)[0])
            patch = 4 * self.sound.chunk_size
            wave = F.pad(wave, (0, -len(wave) % patch))
            found = self.sound.encode(wave[None].to(self.device), self.sound.sample_rate)
            if len(self.voices) > 7:
                self.voices.clear()
            self.voices[key] = found[0].T.reshape(-1, 4, found.shape[1]).to(self.dtype)
        return key, self.voices[key]

    def _prepare(self, text, voice, takes):
        """Run the reference and the text through both language models, once for all takes of the same text."""
        key, patches = self.voice(voice)
        if self.prompt and self.prompt[0] == (key, text) and len(self.caches[0]) >= takes:
            return self.prompt[1:]
        self.prompt = None
        ids = torch.tensor([REF, *[0] * len(patches), REF_END, *self.tokens(text), AUDIO])
        length, sound = len(ids), slice(1, 1 + len(patches))
        if length >= self.cache:
            raise ValueError("KV cache is full")
        x = self.embedding[ids].to(self.device, self.dtype)
        heard = torch.zeros(length, self.embedding.shape[1], device=self.device, dtype=self.dtype)
        heard[sound] = x[sound] = self._encode(patches)
        count = len(self.base.layers) + len(self.residual.layers)
        if self.caches is None or len(self.caches[0]) < takes:
            self.caches = None
            homes = [self._home(i < len(self.base.layers)) for i in range(count)]
            self.caches = [torch.zeros(takes, self.cache, 2 * GROUPS, SIZE, device=home, dtype=kind) for home, kind in homes]
        first = [cache[:1] for cache in self.caches]
        x = self.base(x[None], first[:len(self.base.layers)], 0)[0]
        x[sound] = self._round(x[sound])
        y = self.residual(self._w("fusion_concat_proj", torch.cat((x, heard), dim=-1))[None], first[len(self.base.layers):], 0)[0]
        for cache in self.caches:
            cache[1:, :length] = cache[:1, :length]
        self.prompt = (key, text), length, x[-1:].clone(), y[-1:].clone()
        return self.prompt[1:]

    def _steps(self, steps):
        """Times of the solver steps and their code for the network."""
        if steps not in self.times:
            t = torch.linspace(1, 0, steps + 1, device=self.device)
            t = t + (torch.cos(torch.pi / 2 * t) - 1 + t)
            half = self.w["solver.time_mlp.linear_1"][0].shape[1] // 2
            turns = torch.exp(torch.arange(half, device=self.device) * -(math.log(10000) / (half - 1)))

            def code(name, time):
                angle = 1000 * time[:, None] * turns
                wave = torch.cat((angle.sin(), angle.cos()), dim=-1).to(self.dtype)
                return self._w(f"solver.{name}.linear_2", F.silu(self._w(f"solver.{name}.linear_1", wave)))

            self.times[steps] = t, code("time_mlp", t) + code("delta_time_mlp", torch.zeros_like(t))
        return self.times[steps]

    def _solve(self, x, hidden, before, guidance, steps):
        """Noise -> the next patch of each take, [takes, 4, 64]. Each step asks the network with and without the text."""
        takes = len(x)
        t, codes = self._steps(steps)
        hidden = hidden.view(takes, 2, -1)
        fixed = torch.cat((hidden, torch.zeros_like(hidden))), self._w("solver.cond_proj", before).repeat(2, 1, 1)
        for i in range(1, steps):  # the first step is skipped, as in voxcpm
            inputs = torch.cat((fixed[0], codes[i].expand(2 * takes, 1, -1), fixed[1],
                                self._w("solver.in_proj", x.to(self.dtype)).repeat(2, 1, 1)), dim=1)
            guided, plain = self._w("solver.out_proj", self.solver(inputs, keep=slice(-4, None))).float().chunk(2)
            plain = plain * ((guided * plain).sum((1, 2), keepdim=True) / ((plain**2).sum((1, 2), keepdim=True) + 1e-8))
            x = x - (t[i] - t[i + 1]) * (plain + guidance * (guided - plain))
        return x.to(self.dtype)

    def forget(self):
        """Give back the memory of the caches."""
        self.caches, self.prompt = None, None

    def _later(self, flags, step):
        """Ask for a few numbers from the GPU without waiting; call the answer to get them."""
        if self.device == "cpu":
            return flags.tolist
        answer = self.answers[step % 2, :len(flags)]
        answer.copy_(flags, non_blocking=True)
        event = torch.mps.Event() if self.apple else torch.cuda.Event()
        event.record(*[] if self.apple else [torch.cuda.current_stream(self.device)])

        def read():
            event.synchronize()
            return answer.tolist()

        return read

    @torch.inference_mode()
    def patches(self, text, voice, generators, guidance, steps, temperature, progress=None):
        """One reading per random generator: [n, 4, 64], or None if the cache was full before its end, and whether it ended in time.
        progress: a function (number of the reading, patches so far, whether its end is reached)."""
        takes = len(generators)
        length, hidden, detail = self._prepare(text, voice, takes)
        hidden, detail = hidden.expand(takes, -1), detail.expand(takes, -1)
        caches = [cache[:takes] for cache in self.caches]
        split = len(self.base.layers)
        before = torch.zeros(takes, 4, 64, device=self.device, dtype=self.dtype)
        words = len(self.tokens(text))
        made, ends, flags = [], [None] * takes, None
        most = min(6 * words + 10, self.cache - length)
        for i in range(most):
            noise = torch.cat([torch.randn(1, 64, 4, device=self.device, generator=g) for g in generators]).transpose(1, 2)
            before = self._solve(noise * temperature, torch.cat((self._w("lm_to_dit_proj", hidden), self._w("res_to_dit_proj", detail)), dim=-1),
                                 before, guidance, steps)
            made.append(before)
            earlier, flags = flags, self._later(self._w("stop_head", F.silu(self._w("stop_proj", hidden))).argmax(dim=-1), i)
            if i > 3:  # the answer about the step before, so the GPU never waits for us; one step too many is made and dropped
                for take, stop in enumerate(earlier()):
                    if stop and ends[take] is None:
                        ends[take] = i
                        if progress:
                            progress(take, i, True)
                if None not in ends:
                    break
            for take in range(takes) if progress else ():
                if ends[take] is None:
                    progress(take, i + 1, False)
            heard = self._encode(before)
            hidden = self._round(self.base(heard[:, None], caches[:split], length + i)[:, 0])
            detail = self.residual(self._w("fusion_concat_proj", torch.cat((hidden, heard), dim=-1))[:, None], caches[split:], length + i)[:, 0]
        made = torch.stack(made, dim=1)
        full = most < 6 * words + 10
        return [None if full and not end else made[take, :end] for take, end in enumerate(ends)], [bool(end) and end < 6 * words for end in ends]

    @torch.inference_mode()
    def read(self, text, voice, seeds, guidance, steps, temperature, progress=None):
        """One mono float32 array per seed, or None if it filled the cache. A reading that does not end is made again, up to three times.
        progress: a function (seed, seconds of speech so far, state); state is "speaking", "ended" (now the sound is made from it) or "done"."""
        text = " ".join(text.split())
        generators = [torch.Generator(self.device).manual_seed(seed) for seed in seeds]
        found, open_takes = [None] * len(seeds), list(range(len(seeds)))
        patch = 4 * self.sound.chunk_size / self.sound.sample_rate  # seconds: 0.16

        def report(take, count, ended):
            progress(seeds[open_takes[take]], count * patch, "ended" if ended else "speaking")

        for _ in range(3):
            made, good = self.patches(text, voice, [generators[take] for take in open_takes], guidance, steps, temperature, progress and report)
            for take, patches in zip(open_takes, made):
                found[take] = patches
            open_takes = [take for take, fine in zip(open_takes, good) if not fine]
            if not open_takes:
                break
        waves = []
        for seed, patches in zip(seeds, found):
            waves.append(None if patches is None else sound_in_pieces(self.sound, patches.reshape(1, -1, 64).transpose(1, 2).float()).numpy())
            if progress:
                progress(seed, 0.0 if patches is None else len(patches) * patch, "done")
        return waves
