"""The fast engine must calculate the same as the voxcpm package. Small networks with random weights, no model files needed."""
import os
import unittest

import torch
from voxcpm.modules.audiovae import AudioVAEConfigV2, AudioVAEV2
from voxcpm.modules.minicpm4 import MiniCPM4Config, MiniCPMModel

from mertvox.fast import HEADS, Layers, MetalMath, TorchMath, faster_sound, sound_in_pieces

ROPE = {"type": "longrope", "long_factor": [1.0] * 64, "short_factor": [1.0] * 64, "original_max_position_embeddings": 256}


def places():
    yield "cpu", TorchMath()
    if torch.backends.mps.is_available() and "GITHUB_ACTIONS" not in os.environ:  # the machines there have no usable Apple GPU
        yield "mps", MetalMath(torch.float32)


class FastTest(unittest.TestCase):
    def setUp(self):
        torch.manual_seed(0)
        config = MiniCPM4Config(bos_token_id=1, eos_token_id=2, hidden_size=64, intermediate_size=96, max_position_embeddings=256,
                                num_attention_heads=HEADS, num_hidden_layers=3, num_key_value_heads=2, rms_norm_eps=1e-5, rope_theta=10000,
                                kv_channels=128, rope_scaling=ROPE, vocab_size=0, use_mup=False, scale_emb=1, dim_model_base=64, scale_depth=1)
        self.slow = MiniCPMModel(config).eval()
        self.x = torch.randn(2, 11, 64)

    def fast(self, device, math):
        weights = self.slow.state_dict(prefix="net.")
        rope = self.slow.rope_emb.cos_cached.to(device), self.slow.rope_emb.sin_cached.to(device)
        return Layers(lambda *names: torch.cat([weights[name] for name in names]).to(device), "net", 3, math, rope)

    @torch.inference_mode()
    def test_all_tokens_at_once(self):
        expected = self.slow(self.x, is_causal=False)[0]
        for device, math in places():
            found = self.fast(device, math)(self.x.to(device))
            self.assertLess((found.cpu() - expected).abs().max(), 1e-4, device)
            last = self.fast(device, math)(self.x.to(device), keep=slice(-4, None))
            self.assertLess((last.cpu() - expected[:, -4:]).abs().max(), 1e-4, device)

    @torch.inference_mode()
    def test_token_by_token_with_a_cache(self):
        expected = self.slow(self.x, is_causal=True)[0]
        for device, math in places():
            net, x = self.fast(device, math), self.x.to(device)
            caches = [torch.full((2, 40, 4, 128), float("nan"), device=device) for _ in range(3)]  # unfilled places must not be read
            parts = [net(x[:, :7], caches, 0)] + [net(x[:, i:i + 1], caches, i) for i in range(7, 11)]
            self.assertLess((torch.cat(parts, dim=1).cpu() - expected).abs().max(), 1e-4, device)

    @torch.inference_mode()
    def test_sound_decoder_in_pieces(self):
        config = AudioVAEConfigV2(encoder_dim=8, encoder_rates=[2, 2], latent_dim=8, decoder_dim=32, decoder_rates=[4, 3, 2])
        slow = AudioVAEV2(config).eval()
        z = torch.randn(1, 8, 130)
        expected = slow.decode(z)[0, 0]
        for device, math in places():
            sound = AudioVAEV2(config).eval()
            sound.load_state_dict(slow.state_dict())
            faster_sound(sound.to(device), math)
            found = sound_in_pieces(sound, z.to(device))
            self.assertEqual(found.shape, expected.shape)
            self.assertLess((found - expected).abs().max(), 1e-4, device)
