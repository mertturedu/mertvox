__all__ = ["MertVox", "voices"]
__version__ = "0.10.0"


def __getattr__(name):
    # Loaded on first use: PyTorch takes seconds to start, and the voice list does not need it.
    if name == "MertVox":
        from .engine import MertVox

        return MertVox
    if name == "voices":
        from .catalog import voices

        return voices
    raise AttributeError(f"module 'mertvox' has no attribute '{name}'")
