"""MertVox: a tuned recipe on top of VoxCPM2 and a Turkish adapter (sources: NOTICE).

Turkish weights = VoxCPM2 + 0.3 * adapter, one 145 MB file. English, Portuguese, French and Italian use the
same adapter with their own voices (those readings were rated good with it); the other languages use plain VoxCPM2.
A voice can have a small file of its own on top (`"adapter"` in voices.json): varen learned from recorded conversations.
The defaults below were chosen by blind listening. Change one thing at a time and compare by ear (see LESSONS.md).
"""
import os
import sys
from pathlib import Path

import numpy as np
import torch

from .catalog import LANGUAGES, VOICES, base_language, check_input, voices  # noqa: F401 (older scripts import them from here)
from .clean import clean, quiet_pauses, shorten_pauses

os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")  # Windows: the download works without symbolic links too

MODEL_REPO = "mertturedu/mertvox"  # one download: base/ (VoxCPM2, unchanged) + the Turkish adapter + the files of single voices
TURKISH_FILE = "mertvox-turkish.safetensors"
VOICE_FILES = sorted({voice["adapter"] for voice in voices().values() if "adapter" in voice})  # small, for Turkish only
TURKISH_SHARE = 0.3  # 1.0 turned the female voice male in our tests
WITH_ADAPTER = {"tr", "en", "pt", "fr", "it"}
CACHE = 1024  # tokens; also part of the tuned recipe (another size gives other takes)
GUIDANCE, STEPS, TEMPERATURE = 1.5, 10, 0.8
TOGETHER = 12  # takes made side by side at most. M5 Pro: 1, 3, 6, 12 takes give 3.5, 7, 9, 11 s of speech per second


def _reporter(progress):
    """A progress bar for huggingface_hub that draws nothing and calls progress(bytes so far, bytes in total)."""
    import threading

    lock = threading.Lock()

    class Bytes:
        """Two of them are made for bytes: what came over the network, and what is in the files. The second one also counts what was already there."""

        def __init__(self, *args, total=0, initial=0, unit="", desc="", **_):
            self.iterable = args[0] if args else None
            self.n, self.total, self.counts = initial, total or 0, unit == "B" and "Downloading" not in (desc or "")

        def update(self, n=1):
            with lock:
                self.n += n or 0
                if self.counts and self.total:
                    progress(min(self.n, self.total), self.total)

        def __iter__(self):
            for thing in self.iterable or ():
                yield thing
                self.update()

        def __enter__(self):
            return self

        def __exit__(self, *error):
            pass

        def __getattr__(self, name):  # close, refresh, set_description and so on
            if name.startswith("__"):
                raise AttributeError(name)
            return lambda *args, **options: None

        @staticmethod
        def get_lock():
            return lock

        @staticmethod
        def set_lock(_):
            pass

    return Bytes


def _download(repo, env, files=None, progress=None, extra=()):
    """Local folder from the environment variable `env`, else the Hugging Face cache (downloads once, resumes). extra: files it can do without."""
    if os.environ.get(env):
        folder = Path(os.environ[env])
        missing = [name for name in files or [] if not list(folder.glob(name))]
        if missing:
            raise SystemExit(f"{env}={folder} is not a complete model folder; missing: {', '.join(missing)}")
        return folder
    from huggingface_hub import snapshot_download
    from huggingface_hub.errors import GatedRepoError, LocalEntryNotFoundError

    try:
        return Path(snapshot_download(repo, allow_patterns=files and [*files, *extra], **({"tqdm_class": _reporter(progress)} if progress else {})))
    except (GatedRepoError, LocalEntryNotFoundError) as error:
        if isinstance(error, LocalEntryNotFoundError) and not isinstance(error.__cause__, GatedRepoError):
            raise SystemExit("NO CONNECTION to huggingface.co and the model is not on this computer yet. Check the internet "
                             "connection and run the same command again; a stopped download continues.") from None
        raise SystemExit(f"ACCESS NEEDED: 1) open https://huggingface.co/{repo} , log in and accept the access conditions  "
                         "2) run: mertvox setup") from None


def model_folder(progress=None):
    """Folder with the model files; downloads them the first time (5.2 GB). progress: a function (bytes so far, bytes in total)."""
    return _download(MODEL_REPO, "MERTVOX_MODEL", ["base/*", TURKISH_FILE], progress, VOICE_FILES)


def local_model():
    """Where the model is on this computer (or None), and the names of the files that are missing. Downloads nothing."""
    from huggingface_hub import snapshot_download
    from huggingface_hub.errors import LocalEntryNotFoundError

    files = ["base/config.json", "base/model.safetensors", "base/audiovae.*", "base/tokenizer.json", TURKISH_FILE]
    try:
        folder = Path(os.environ.get("MERTVOX_MODEL") or snapshot_download(MODEL_REPO, local_files_only=True))
    except LocalEntryNotFoundError:
        return None, files
    return folder, [name for name in files if not list(folder.glob(name))]


def adapters(lang, adapter=None, voice=None):
    """LoRA files on top of VoxCPM2 for a language and a voice. Readings with the same answer can share one loaded engine."""
    language = base_language(lang)
    built_in = language == "tr" or (language in WITH_ADAPTER and not adapter)
    own = voices().get(voice or "", {}).get("adapter") if language == "tr" and not adapter else None
    return [TURKISH_FILE] * built_in + [str(file) for file in (own, adapter) if file]


class MertVox:
    def __init__(self, lang="en", device=None, exact=False, adapter=None, original=False, dtype=None, compile=False, progress=None, voice=None):
        """device: "cuda", "mps" or "cpu"; default: the environment variable MERTVOX_DEVICE, else the best one of this computer.
        original=True runs the voxcpm package itself: slower, about twice the memory, and the readings of version 0.6.0
        for the same seed. Without it fast.py does the same calculations; rounding differs, so a seed gives another take.
        exact=True (includes original) blends the full Turkish model from the folder MERTVOX_FULL (see NOTICE) and reproduces tests/reference_tr.wav.
        dtype: float16 on graphics cards if not given (bfloat16 rounds more, see LESSONS.md); the processor always uses float32. compile=True: torch.compile, for NVIDIA GPUs, not tested yet.
        adapter: your own LoRA file from training/train_mac.py. For Turkish it is added on top of the built-in adapter, for
        other languages it replaces it (the training tool starts from plain VoxCPM2).
        progress: a function (bytes so far, bytes in total) that is called while the model is loaded.
        voice: the voice you will use first. Only needed to save time: a voice with its own weights (varen) makes takes() load the model again."""
        self.lang = lang.lower().replace("_", "-")
        self.adapter, self.warning = adapter, ""
        self.options = device or os.environ.get("MERTVOX_DEVICE") or None, exact, original, dtype, compile
        self._load(voice, progress)

    def _load(self, voice, progress=None):
        """Load the weights for the language and the voice."""
        device, exact, original, dtype, compile = self.options
        folder = model_folder()
        base = folder / "base"
        self.fast = self.model = None
        self.files = adapters(self.lang, self.adapter, voice)
        files = [folder / file if file in (TURKISH_FILE, *VOICE_FILES) else Path(file) for file in self.files]
        for file in [file for file in files if file.name in VOICE_FILES and not file.is_file()]:
            files.remove(file)
            print(f"{file.name} is not on this computer yet, so '{voice}' reads with the general weights. With an internet connection, run: mertvox setup", file=sys.stderr)
        if not (original or exact):
            from voxcpm.model.utils import resolve_runtime_device

            from .cpu import ProcessorMath, look
            from .fast import FastVoxCPM2

            self.free()  # memory of an engine that is gone still looks used
            plan = look(resolve_runtime_device(device, "cuda"))
            self.warning = plan.warning
            if self.warning:
                print(self.warning, file=sys.stderr)
            if plan.device == "cpu":  # never 16 bits: most processors are many times slower with them
                dtype = torch.float32
            self.fast = FastVoxCPM2(base, files, plan.device, dtype, CACHE, math=ProcessorMath() if plan.device == "cpu" else None,
                                    away=ProcessorMath() if plan.split else None, compile=compile, progress=progress)
            self.sample_rate = self.fast.sample_rate
            self.free()
            return
        from voxcpm import VoxCPM
        from voxcpm.model import voxcpm2

        # The package calculates with bfloat16 on processors too. Some of them stop the program then ("illegal instruction",
        # seen on one of eight Windows test computers), and most are many times slower with it.
        chosen = voxcpm2.pick_runtime_dtype
        if not hasattr(chosen, "for_mertvox"):
            def choose(device, dtype):
                return "float32" if device == "cpu" else chosen(device, dtype)

            choose.for_mertvox = True
            voxcpm2.pick_runtime_dtype = choose
        self.model = VoxCPM.from_pretrained(str(base), load_denoiser=False, optimize=False, device=device)
        self.sample_rate = self.model.tts_model.sample_rate
        for file in files:
            if file.name == TURKISH_FILE and exact and base_language(self.lang) == "tr":
                if not os.environ.get("MERTVOX_FULL"):
                    raise SystemExit("--exact needs the full Turkish model: put its files in a folder and set MERTVOX_FULL=/that/folder (source: NOTICE)")
                self._blend(base, _download(None, "MERTVOX_FULL", ["model.safetensors"]), TURKISH_SHARE)
            else:
                self._add(file)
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

    def say(self, text, voice=None, seed=1, cleaned=None):
        """Read the whole text in one pass and return a mono float32 array at `self.sample_rate`.

        `voice`: a name from voices(), or the path of a clean 5-15 s recording you have permission to use.
        The same text sounds different with every seed: make several takes and choose by ear.
        `cleaned`: remove the hiss the model adds (clean.py). Default: on, except for Turkish, where only
        the voices that need it (`"clean"` in voices.json) get it. `"longest_pause"` there shortens long pauses,
        `"guidance"` replaces GUIDANCE for that voice.
        """
        return self.takes(text, voice, [seed], cleaned)[0]

    def takes(self, text, voice=None, seeds=(1, 2, 3), cleaned=None, progress=None):
        """Several readings of one text, one per seed, made side by side: much faster than one after the other.
        A reading that did not fit into the cache is None; if none of them fits there is a ValueError.
        progress: a function (seed, seconds of speech so far, state), called all the time; state is "speaking", "ended" or "done"."""
        path = check_input(text, self.lang, voice)
        if adapters(self.lang, self.adapter, voice) != self.files:
            self._load(voice)
        own = voices().get(voice or "", {})
        guidance = own.get("guidance", GUIDANCE)
        if self.fast:
            waves = [wave for i in range(0, len(seeds), TOGETHER)
                     for wave in self._together(text, path, seeds[i:i + TOGETHER], guidance, progress)]
            if all(wave is None for wave in waves):
                raise ValueError("KV cache is full: the text is too long for one reading, split it")
        else:
            waves = []
            for seed in seeds:
                waves.append(self._original(text, path, seed, guidance))
                if progress:
                    progress(seed, len(waves[-1]) / self.sample_rate, "done")
        self.free()
        return [None if wave is None else self._finish(wave, own, cleaned) for wave in waves]

    def _together(self, text, path, seeds, guidance, progress=None):
        """Read side by side; in smaller groups if the memory of the graphics card is not enough."""
        try:
            return self.fast.read(text, path, seeds, guidance, STEPS, TEMPERATURE, progress)
        except RuntimeError as error:
            if "out of memory" not in str(error) or len(seeds) == 1:
                raise
        self.fast.forget()
        self.free()
        half = len(seeds) // 2
        return self._together(text, path, seeds[:half], guidance, progress) + self._together(text, path, seeds[half:], guidance, progress)

    def _original(self, text, path, seed, guidance):
        torch.manual_seed(seed)
        np.random.seed(seed)
        wave = self.model.generate(text=text.strip(), reference_wav_path=str(path), inference_timesteps=STEPS, cfg_value=guidance)
        return np.asarray(wave, np.float32).squeeze()

    def _finish(self, wave, own, cleaned):
        if cleaned if cleaned is not None else own.get("clean", base_language(self.lang) != "tr"):
            wave = quiet_pauses(clean(wave, self.sample_rate), self.sample_rate)
        if "longest_pause" in own:
            wave = shorten_pauses(wave, self.sample_rate, own["longest_pause"])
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
