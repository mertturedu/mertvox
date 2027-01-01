"""Computers without a strong graphics card: how the processor stores and multiplies the matrices, and what fits into the memory.

The model is stored in 16 bits (bfloat16). Most processors cannot calculate with that type and become many times slower, so all
calculations here use float32. Only the matrices may be STORED smaller: as float16, in half of the memory. Each number is turned into
float32 right before it is used. PyTorch's library for this (fbgemm) needs an Intel or AMD processor with AVX2, and only the Linux
builds contain it (checked in the files of 2.9.1). On Windows, and everywhere else, the matrices stay in float32.
"""
import os
import sys
from typing import NamedTuple

import torch

from .fast import TorchMath

GB = 1e9
# GB needed: weights, cache, sound decoder, working memory. Worked out from the tensors on an Apple GPU; not tried on NVIDIA cards.
WHOLE_ON_CARD, PART_ON_CARD = 5.6, 3.6
SMALL_ON_PROCESSOR, FULL_ON_PROCESSOR = 7, 12
SYSTEM = 3  # what the operating system and a browser take


class ProcessorMath(TorchMath):
    """Stores the matrices in 16 bits where that works."""

    def __init__(self):
        self.small = "fbgemm" in torch.backends.quantized.supported_engines
        if self.small:
            torch.backends.quantized.engine = "fbgemm"

    def pack(self, weight, bias=None):
        weight, bias = weight.float(), None if bias is None else bias.float()
        return torch.ops.quantized.linear_prepack_fp16(weight, bias) if self.small else super().pack(weight, bias)

    def linear(self, x, packed):
        return torch.ops.quantized.linear_dynamic_fp16(x, packed) if self.small else super().linear(x, packed)


class Plan(NamedTuple):
    device: str
    split: bool = False  # the large language model stays in the main memory, the rest is on the card
    warning: str = ""


def plan(device, card=None, memory=None, small=None):
    """What to run where. card: free GB on the graphics card, memory: GB of the computer (both None: unknown), small: 16 bit storage works."""
    small = ProcessorMath().small if small is None else small
    if device.startswith("cuda") and card is not None:
        if card >= WHOLE_ON_CARD:
            return Plan(device)
        if card >= PART_ON_CARD:
            return Plan(device, True, f"The graphics card has {card:.1f} GB free and the whole model needs {WHOLE_ON_CARD}. "
                                      "Its largest part runs on the processor now, which is slower. Close other programs that use the card.")
        why = f"The graphics card has only {card:.1f} GB free ({PART_ON_CARD} needed), so the processor does the work. "
    elif device != "cpu":
        return Plan(device)
    else:
        why = ""
    need = SMALL_ON_PROCESSOR if small else FULL_ON_PROCESSOR
    slow = "Without a graphics card one second of speech takes several seconds of work."
    if memory is not None and memory < need + SYSTEM:
        return Plan("cpu", warning=f"{why}NOT ENOUGH MEMORY: this computer has {memory:.0f} GB and the model alone needs about {need} GB. "
                                   "It may take minutes per sentence or stop. Close other programs, or use a computer with 16 GB.")
    return Plan("cpu", warning=why + slow)


def look(device):
    """The plan for this computer."""
    card = torch.cuda.mem_get_info(device)[0] / GB if device.startswith("cuda") else None
    return plan(device, card, computer_memory())


def computer_memory():
    """GB of the computer, or None."""
    if sys.platform == "win32":
        import ctypes

        class Status(ctypes.Structure):  # MEMORYSTATUSEX
            _fields_ = [("length", ctypes.c_ulong), ("load", ctypes.c_ulong), ("total", ctypes.c_ulonglong)] + [
                (f"other{i}", ctypes.c_ulonglong) for i in range(6)]

        status = Status(length=ctypes.sizeof(Status))
        return status.total / GB if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)) else None
    try:
        return os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / GB
    except (AttributeError, ValueError, OSError):
        return None
