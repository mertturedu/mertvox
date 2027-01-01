"""Boxes, colours and a running clock for the terminal. Standard library only."""
import os
import shutil
import sys
import threading
import time
import unicodedata

FRAMES = "⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏"
STYLES = {"bold": 1, "dim": 2, "red": 31, "green": 32, "yellow": 33, "pink": 35, "cyan": 36}


def ready():
    """Make input and output safe for every script. For pipes and files Windows uses an old code page that has no "ş" or "✓"."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding=stream.encoding if stream.isatty() else "utf-8", errors="replace")
    if hasattr(sys.stdin, "reconfigure") and not sys.stdin.isatty():
        sys.stdin.reconfigure(encoding="utf-8-sig")


def understands_codes(stream):
    """Is this a terminal that understands colour and cursor codes? Windows consoles must be asked to."""
    if not stream.isatty() or os.environ.get("TERM") == "dumb":
        return False
    if os.name != "nt":
        return True
    import ctypes
    import msvcrt

    try:
        handle, mode = ctypes.c_void_p(msvcrt.get_osfhandle(stream.fileno())), ctypes.c_ulong()
        console = ctypes.windll.kernel32
        return bool(console.GetConsoleMode(handle, ctypes.byref(mode)) and console.SetConsoleMode(handle, mode.value | 4))
    except (OSError, ValueError):
        return False


def paint(text, *styles, stream=None):
    if "NO_COLOR" in os.environ or not understands_codes(stream or sys.stdout):
        return text
    return f"\033[{';'.join(str(STYLES[s]) for s in styles)}m{text}\033[0m"


def width(text):
    return sum(0 if unicodedata.combining(c) else 2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in text)


def fit(text, size):
    """Cut or fill a text to exactly `size` columns."""
    if width(text) > size:
        while width(text) > size - 1:
            text = text[:-1]
        text += "…"
    return text + " " * (size - width(text))


def box(title, lines, color="cyan"):
    most = max(40, shutil.get_terminal_size((80, 24)).columns - 2)
    inner = min(most, max(width(line) for line in [title, *lines]) + 4)
    title = fit(title, min(width(title), inner - 4))
    print("\n" + paint("╭─ ", color) + paint(title, "bold") + paint(" " + "─" * (inner - width(title) - 3) + "╮", color))
    for line in lines:
        print(paint("│", color) + "  " + fit(line, inner - 4) + "  " + paint("│", color))
    print(paint("╰" + "─" * inner + "╯", color), flush=True)


class Running:
    """Shows that something is going on, with the time it takes: `with Running("Reading take 1 of 3"): ...`"""

    def __init__(self, name):
        self.name = name
        self.stream = sys.stdout  # kept, because the work inside may send sys.stdout to a log file
        self.live = understands_codes(self.stream)
        self.done = threading.Event()

    def _line(self, mark, color):
        seconds = int(time.monotonic() - self.start)
        clock = f"{seconds // 60:02d}:{seconds % 60:02d}"
        return f"  {paint(mark, color, 'bold', stream=self.stream)} {self.name}  {paint(clock, 'dim', stream=self.stream)}"

    def _spin(self):
        turn = 0
        while not self.done.wait(0.2):
            turn += 1
            self.stream.write("\r\033[K" + self._line(FRAMES[turn % len(FRAMES)], "cyan"))
            self.stream.flush()

    def __enter__(self):
        self.start = time.monotonic()
        if self.live:
            self.thread = threading.Thread(target=self._spin, daemon=True)
            self.thread.start()
        return self

    def __exit__(self, kind, value, trace):
        self.done.set()
        if self.live:
            self.thread.join()
        self.stream.write(("\r\033[K" if self.live else "") + self._line(*(("✗", "red") if kind else ("✓", "green"))) + "\n")
        self.stream.flush()
        return False
