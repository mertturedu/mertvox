"""MertVox: a tuned recipe on top of VoxCPM2 and Trendyol-TTS.

Turkish weights = VoxCPM2 + 0.3 * Trendyol-TTS adapter, one 145 MB file. Other languages use plain VoxCPM2.
The defaults below were chosen by blind listening. Change one thing at a time and compare by ear (see LESSONS.md).
"""
import json
import os
from pathlib import Path

import numpy as np
import torch

MODEL_REPO = "mertturedu/mertvox"  # one download: base/ (VoxCPM2, unchanged) + the Turkish adapter
TURKISH_FILE = "mertvox-turkish.safetensors"
FULL_REPO = "Trendyol/Trendyol-TTS"  # only for exact=True
TURKISH_SHARE = 0.3  # 1.0 turned the female voice male in our tests
CACHE = 1024  # tokens; also part of the tuned recipe (another size gives other takes)
MAX_CHARACTERS = 1200
GUIDANCE, STEPS, TEMPERATURE = 1.5, 10, 0.8
VOICES = Path(__file__).parent / "voices"


def voices():
    return json.loads((VOICES / "voices.json").read_text(encoding="utf-8"))


def _download(repo, env, files=None):
    """Local folder from the environment variable `env`, else the Hugging Face cache (downloads once, resumes)."""
    if os.environ.get(env):
        return Path(os.environ[env])
    from huggingface_hub import snapshot_download
    from huggingface_hub.errors import GatedRepoError, LocalEntryNotFoundError

    try:
        return Path(snapshot_download(repo, allow_patterns=files))
    except (GatedRepoError, LocalEntryNotFoundError) as error:
        if isinstance(error, LocalEntryNotFoundError) and not isinstance(error.__cause__, GatedRepoError):
            raise
        raise SystemExit(f"ACCESS NEEDED: 1) open https://huggingface.co/{repo} , log in and accept the access request  "
                         "2) run: hf auth login  3) run the same command again") from None


class MertVox:
    def __init__(self, lang="tr", device=None, exact=False, adapter=None):
        """exact=True blends the full Trendyol-TTS model (5 GB more to download) and reproduces tests/reference_tr.wav.
        adapter: your own LoRA file from training/train_mac.py, added on top."""
        from voxcpm import VoxCPM

        self.lang = lang
        folder = _download(MODEL_REPO, "MERTVOX_MODEL", ["base/*", TURKISH_FILE])
        base = folder / "base"
        self.model = VoxCPM.from_pretrained(str(base), load_denoiser=False, optimize=False, device=device)
        self.sample_rate = self.model.tts_model.sample_rate
        if lang.split("-")[0] == "tr":
            if exact:
                self._blend(base, _download(FULL_REPO, "MERTVOX_FULL", ["model.safetensors"]), TURKISH_SHARE)
            else:
                self._add(folder / TURKISH_FILE)
        if adapter:
            self._add(adapter)
        self._tune(TEMPERATURE)

    @torch.no_grad()
    def _blend(self, base, other, share):
        from safetensors import safe_open

        own = dict(self.model.tts_model.named_parameters())
        with safe_open(str(base / "model.safetensors"), "pt") as a, safe_open(str(other / "model.safetensors"), "pt") as b:
            for name in a.keys():
                if name not in own:
                    continue
                difference = b.get_tensor(name).float() - a.get_tensor(name).float()
                weight = own[name]
                weight.copy_((weight.float() + share * difference.to(weight.device)).to(weight.dtype))
        self.free()

    @torch.no_grad()
    def _add(self, file):
        """Add a LoRA file. The strength of the Turkish one (0.3) is already inside it."""
        from safetensors.torch import load_file

        own, adapter = dict(self.model.tts_model.named_parameters()), load_file(str(file))
        for name in (key[:-7] for key in adapter if key.endswith(".lora_A")):
            weight = own[name + ".weight"]
            change = adapter[name + ".lora_B"].float() @ adapter[name + ".lora_A"].float()
            weight.copy_((weight.float() + change.to(weight.device)).to(weight.dtype))
        self.free()

    def _tune(self, temperature):
        """Temperature, solver and cache size of the listening tests. VoxCPM.generate() has no options for them."""
        tts = self.model.tts_model
        decoder = tts.feat_decoder
        forward = decoder.forward

        def warmed(*args, **kwargs):
            kwargs["temperature"] = temperature
            return forward(*args, **kwargs)

        def solve(x, t_span, mu, cond, cfg_value=1.0, use_cfg_zero_star=True):
            # Same method as VoxCPM's solver, but step sizes come straight from t_span, so rounding differs.
            zeros = torch.zeros(2, device=x.device, dtype=x.dtype)
            for i in range(max(1, int(len(t_span) * 0.04)), len(t_span) - 1):
                both = decoder.estimator(x.repeat(2, 1, 1), torch.cat((mu, torch.zeros_like(mu))), t_span[i].repeat(2),
                                         cond.repeat(2, 1, 1), zeros)
                guided, plain = both[:1], both[1:]
                plain = plain * ((guided * plain).sum() / ((plain**2).sum() + 1e-8))
                x = x - (t_span[i] - t_span[i + 1]) * (plain + cfg_value * (guided - plain))
            return x

        decoder.forward, decoder.solve_euler = warmed, solve
        for lm in (tts.base_lm, tts.residual_lm):
            lm.setup_cache(1, CACHE, tts.device, next(tts.base_lm.parameters()).dtype)

    @staticmethod
    def free():
        if torch.backends.mps.is_available():
            torch.mps.empty_cache()
        elif torch.cuda.is_available():
            torch.cuda.empty_cache()

    def say(self, text, voice=None, seed=1):
        """Read the whole text in one pass and return a mono float32 array at `self.sample_rate`.

        `voice`: a name from voices(), or the path of a clean 5-15 s recording you have permission to use.
        The same text sounds different with every seed: make several takes and choose by ear.
        """
        language = self.lang.split("-")[0]
        voice = voice or ("narrator" if language == "tr" else language if language in voices() else "donor")
        path = VOICES / f"{voice}.wav" if voice in voices() else Path(voice)
        if not path.exists():
            raise FileNotFoundError(f"unknown voice '{voice}'; use one of {', '.join(voices())} or the path of a wav file")
        if not text.strip():
            raise ValueError("the text is empty")
        if len(text) > MAX_CHARACTERS:
            raise ValueError(f"the text has {len(text)} characters, the limit is {MAX_CHARACTERS}: split it at a paragraph")
        torch.manual_seed(seed)
        np.random.seed(seed)
        wave = self.model.generate(text=text.strip(), reference_wav_path=str(path), cfg_value=GUIDANCE, inference_timesteps=STEPS)
        wave = np.asarray(wave, np.float32).squeeze()
        self.free()
        return _trim(wave / (np.abs(wave).max() + 1e-9) * 0.85, self.sample_rate)


def _trim(wave, rate):
    """Cut silence at both ends, keep a short natural tail, fade in and out."""
    n = rate // 100
    level = np.array([np.sqrt((wave[i:i + n] ** 2).mean()) for i in range(0, len(wave) - n, n)])
    loud = np.where(level > level.max() * 0.02)[0]
    wave = wave[max(0, loud[0] - 10) * n:(loud[-1] + 18) * n].copy()
    start, end = min(len(wave), rate // 125), min(len(wave), rate // 25)
    wave[:start] *= np.linspace(0, 1, start)
    wave[-end:] *= np.linspace(1, 0, end)
    return wave
