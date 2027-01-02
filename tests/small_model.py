"""A tiny random model with the same files as the real one (a few MB instead of 5 GB). It makes noise, not speech, but
every step from the text to the wav file is the real one: python tests/small_model.py FOLDER"""
import json
import sys
from pathlib import Path

import torch
from safetensors.torch import save_file
from tokenizers import Tokenizer, models, normalizers

LETTERS = "▁abcdefghijklmnopqrstuvwxyzçğıöşüâéñ.,!?'"
CONFIG = {
    "architecture": "voxcpm2",
    "lm_config": {
        "bos_token_id": 1, "eos_token_id": 2, "hidden_size": 32, "intermediate_size": 64, "max_position_embeddings": 2048,
        "num_attention_heads": 16, "num_hidden_layers": 2, "num_key_value_heads": 2, "rms_norm_eps": 1e-5, "rope_theta": 10000, "kv_channels": 128,
        "rope_scaling": {"type": "longrope", "long_factor": [1.0] * 64, "short_factor": [1.0] * 64, "original_max_position_embeddings": 2048},
        "vocab_size": 200, "use_mup": False, "scale_emb": 12, "dim_model_base": 256, "scale_depth": 1.4},
    "patch_size": 4, "feat_dim": 64, "scalar_quantization_latent_dim": 16, "scalar_quantization_scale": 9,
    "residual_lm_num_layers": 1, "residual_lm_no_rope": True,
    "encoder_config": {"hidden_dim": 32, "ffn_dim": 64, "num_heads": 16, "num_layers": 1, "kv_channels": 128},
    "dit_config": {"hidden_dim": 32, "ffn_dim": 64, "num_heads": 16, "num_layers": 1, "kv_channels": 128, "cfm_config": {}},
    "audio_vae_config": {"encoder_dim": 4, "encoder_rates": [2, 5, 8, 8], "latent_dim": 64, "decoder_dim": 64, "decoder_rates": [8, 6, 5, 2, 2, 2],
                         "sr_bin_boundaries": [20000, 30000, 40000], "sample_rate": 16000, "out_sample_rate": 48000},
    "max_length": 2048, "device": "cuda", "dtype": "bfloat16",
}


def make(folder):
    from voxcpm.model.voxcpm2 import AudioVAEV2, VoxCPM2Model, VoxCPMConfig

    base = Path(folder) / "base"
    base.mkdir(parents=True, exist_ok=True)
    (base / "config.json").write_text(json.dumps(CONFIG), encoding="utf-8")
    names = ["<unk>", "<s>", "</s>", *LETTERS]
    vocabulary = {name: number for number, name in enumerate(names)}
    tokenizer = Tokenizer(models.BPE(vocabulary, [], unk_token="<unk>"))  # no merges: one token for each letter
    tokenizer.normalizer = normalizers.Replace(" ", "▁")
    tokenizer.save(str(base / "tokenizer.json"))
    (base / "tokenizer_config.json").write_text(json.dumps({"tokenizer_class": "LlamaTokenizerFast", "unk_token": "<unk>"}), encoding="utf-8")

    torch.manual_seed(0)
    config = VoxCPMConfig.model_validate(CONFIG)
    model = VoxCPM2Model(config, tokenizer_stub(), AudioVAEV2(config.audio_vae_config), device="cpu")
    with torch.no_grad():  # always ask for the end, so that a reading has four steps
        model.stop_proj.weight.zero_(), model.stop_proj.bias.fill_(1)
        model.stop_head.weight[0], model.stop_head.weight[1] = 0, 1
    weights = {name: value.contiguous().clone() for name, value in model.state_dict().items()}
    torch.save({name[10:]: value for name, value in weights.items() if name.startswith("audio_vae.")}, base / "audiovae.pth")
    save_file({name: value for name, value in weights.items() if not name.startswith("audio_vae.")}, str(base / "model.safetensors"))
    name = "base_lm.layers.0.self_attn.q_proj"
    for file in ("mertvox-turkish.safetensors", "mertvox-varen.safetensors"):
        save_file({f"{name}.lora_A": torch.randn(2, 32), f"{name}.lora_B": torch.randn(2048, 2)}, str(Path(folder) / file))


def tokenizer_stub():
    class Nothing:
        vocab = {}

    return Nothing()


if __name__ == "__main__":
    make(sys.argv[1])
