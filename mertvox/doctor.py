"""mertvox doctor: what this computer has, what will be used, and for each problem the way to solve it. Downloads nothing."""
import importlib.util
import os
import platform
import shutil
import subprocess
import sys
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

from .screen import paint

DOWNLOAD, MEMORY = 5.1, 7  # GB: size of the model, free memory while it speaks
TORCH = "torch==2.9.1 torchaudio==2.9.1"


def torch_command(build="auto"):
    """The command that replaces PyTorch. https://pytorch.org/get-started/previous-versions and https://docs.astral.sh/uv/guides/integration/pytorch"""
    if importlib.util.find_spec("pip") is None:  # an environment made by uv
        return f"uv pip install --torch-backend={build} --reinstall-package torch --reinstall-package torchaudio {TORCH}"
    build = "cu128" if build == "auto" else build
    return f"pip uninstall -y torch torchaudio   and then   pip install {TORCH} --index-url https://download.pytorch.org/whl/{build}"


def nvidia_cards():
    """What the NVIDIA driver says: 'name, driver, memory' for every card."""
    if not shutil.which("nvidia-smi"):
        return []
    try:
        answer = subprocess.run(["nvidia-smi", "--query-gpu=name,driver_version,memory.total", "--format=csv,noheader"],
                                capture_output=True, text=True, errors="replace", timeout=20)
    except (OSError, subprocess.TimeoutExpired):
        return []
    return [line.strip() for line in answer.stdout.splitlines() if line.strip()] if answer.returncode == 0 else []


def amd_card():
    """Is there an AMD graphics chip? Linux only: PyTorch has no AMD build for other systems."""
    found = []
    for file in Path("/sys/class/drm").glob("card*/device/vendor"):
        try:
            found.append(file.read_text().strip() == "0x1002")
        except OSError:
            pass
    return any(found)


def check_system():
    name = "macOS " + platform.mac_ver()[0] if sys.platform == "darwin" else f"{platform.system()} {platform.release()}"
    yield "ok", "System", f"{name}, {platform.machine()}, {os.cpu_count()} processor cores", None
    python = f"{platform.python_version()} in {sys.prefix}"
    yield ("ok", "Python", python, None) if (3, 10) <= sys.version_info[:2] <= (3, 13) else (
        "problem", "Python", python, "use Python 3.10-3.13, best 3.12: uv venv --python 3.12")


def check_torch():
    try:
        import torch
    except (ImportError, OSError) as error:  # OSError: a library of the system is missing
        fix = torch_command()
        if os.name == "nt" and not isinstance(error, ModuleNotFoundError):
            fix = "install the Microsoft Visual C++ files from https://aka.ms/vs/17/release/vc_redist.x64.exe and restart the computer"
        yield "problem", "PyTorch", f"does not start: {error}", fix
        return
    hip = getattr(torch.version, "hip", None)
    kind = f"for NVIDIA, CUDA {torch.version.cuda}" if torch.version.cuda else f"for AMD, ROCm {hip}" if hip else (
        "for Apple and processor" if sys.platform == "darwin" else "for the processor only")
    yield "ok", "PyTorch", f"{torch.__version__}, {kind}", None

    cards = nvidia_cards()
    if cards and not torch.cuda.is_available():
        if torch.version.cuda:
            yield "problem", "NVIDIA", f"{cards[0]}: PyTorch cannot use it", (
                "update the NVIDIA driver (https://www.nvidia.com/drivers) and restart; if that does not help: " + torch_command())
        else:
            yield "problem", "NVIDIA", f"{cards[0]}: you have this card, but a PyTorch without NVIDIA support", torch_command()
    elif hip and not torch.cuda.is_available():
        yield "problem", "AMD", "PyTorch for AMD is installed, but finds no card", (
            "check that ROCm supports your card, and allow your user to use it: sudo usermod -aG render,video $USER , then log in again")
    elif not cards and amd_card() and not hip:
        yield "note", "AMD", "there is an AMD graphics chip that is not used", "if ROCm supports your card: " + torch_command("rocm6.4")
    yield check_device(torch)


def check_device(torch):
    """Calculate something small on the device that the engine will choose."""
    from .cpu import look

    device = wish = os.environ.get("MERTVOX_DEVICE")
    try:
        from voxcpm.model.utils import resolve_runtime_device

        device = resolve_runtime_device(wish or None, "cuda")
        kind = torch.float32 if device == "cpu" else torch.float16
        square = torch.ones(64, 64, device=device, dtype=kind)
        assert (square @ square).float().sum().item() == 64**3
        memory = torch.cuda.get_device_properties(device).total_memory / 1e9 if device.startswith("cuda") else None
        warning = look(device).warning
    except Exception as error:
        reason = str(error).splitlines()[0] if str(error) else type(error).__name__
        if "out of memory" in reason:
            fix = "close the other programs that use the graphics card"
        elif wish:
            fix = "remove the environment variable MERTVOX_DEVICE"
        elif torch.version.cuda:
            fix = torch_command("cu126") + "   (this build also knows older cards)"
        else:
            fix = "use the processor: set the environment variable MERTVOX_DEVICE=cpu"
        return "problem", "Device", f"{device} does not work: {reason}", fix
    if memory:
        text = f"{device}, {torch.cuda.get_device_name(device)}, {memory:.0f} GB"
        return ("note", "Device", text, warning) if warning else ("ok", "Device", text, None)
    if device == "cpu":
        return "note", "Device", "cpu (the processor)", warning
    return "ok", "Device", "mps (the Apple graphics chip)" if device == "mps" else device, None


def check_packages():
    try:
        import librosa
        import numba  # noqa: F401 (librosa loads it only when it needs it)

        librosa.resample  # noqa: B018
        import voxcpm  # noqa: F401
    except Exception as error:
        yield "problem", "VoxCPM", f"does not start: {type(error).__name__}: {error}", (
            "install again, in the mertvox folder: " + ("pip" if importlib.util.find_spec("pip") else "uv pip") + " install --upgrade -e .")
        return
    yield "ok", "VoxCPM", version("voxcpm"), None


def check_memory():
    try:
        import psutil
    except ImportError:
        return
    memory = psutil.virtual_memory()
    free, text = memory.available / 1e9, f"{memory.available / 1e9:.0f} GB free of {memory.total / 1e9:.0f} GB"
    yield ("ok", "Memory", text, None) if free >= MEMORY else (
        "note", "Memory", text, f"close other large programs: about {MEMORY} GB should be free while the model loads")


def check_model():
    from huggingface_hub import HfApi, constants, get_token, snapshot_download
    from huggingface_hub.errors import GatedRepoError, LocalEntryNotFoundError

    from .engine import MODEL_REPO, TURKISH_FILE

    files = ["base/config.json", "base/model.safetensors", "base/audiovae.*", "base/tokenizer.json", TURKISH_FILE]
    own = os.environ.get("MERTVOX_MODEL")
    try:
        folder = Path(own or snapshot_download(MODEL_REPO, local_files_only=True))
        missing = [name for name in files if not list(folder.glob(name))]
    except LocalEntryNotFoundError:
        folder, missing = None, files
    if not missing:
        yield "ok", "Model", f"on this computer: {folder}", None
        return
    if own:
        yield "problem", "Model", f"MERTVOX_MODEL={own} is not complete; missing: {', '.join(missing)}", "correct or remove the environment variable MERTVOX_MODEL"
        return
    yield "note", "Model", f"not downloaded yet ({DOWNLOAD} GB)", "it is downloaded with the first reading, or now: mertvox check"
    place = Path(constants.HF_HUB_CACHE)
    place = next(folder for folder in [place, *place.parents] if folder.exists())
    free = shutil.disk_usage(place).free / 1e9
    yield ("ok", "Disk", f"{free:.0f} GB free in {place}", None) if free > DOWNLOAD + 1 else (
        "problem", "Disk", f"only {free:.1f} GB free in {place}", "make space, or set the environment variable HF_HOME to a folder on another disk")
    page = f"https://huggingface.co/{MODEL_REPO}"
    if not get_token():
        yield "problem", "Login", "you are not logged in to Hugging Face", f"open {page} , log in and accept the conditions, then run: hf auth login"
        return
    try:
        HfApi().auth_check(MODEL_REPO)
        yield "ok", "Login", "the model is open to you", None
    except GatedRepoError:
        yield "problem", "Login", "the model is still closed to you", f"open {page} with the same account and accept the conditions"
    except Exception as error:
        yield "problem", "Login", f"could not be checked ({type(error).__name__})", "check the internet connection; if it works, run: hf auth login"


def check_sound():
    from .studio import player

    yield ("ok", "Sound", Path(player()[0]).name if os.name != "nt" else "Windows", None) if player() else (
        "note", "Sound", "no program to play sound", "the studio still writes the wav files; to hear them there install ffmpeg")


def doctor():
    """Print the report. Returns the number of problems."""
    try:
        print(f"MertVox {version('mertvox')}")
    except PackageNotFoundError:
        print("MertVox (not installed, used from its folder)")
    problems = 0
    for check in (check_system, check_torch, check_packages, check_memory, check_model, check_sound):
        for state, name, text, fix in check():
            mark, color = {"ok": ("✓", "green"), "note": ("!", "yellow"), "problem": ("✗", "red")}[state]
            print(f"  {paint(mark, color, 'bold')} {name:<8} {text}")
            if fix:
                print(f"             → {fix}")
            problems += state == "problem"
    print("Ready." if not problems else f"{problems} problem{'s' * (problems > 1)} to solve: follow the arrows, then run 'mertvox doctor' again.")
    return problems
