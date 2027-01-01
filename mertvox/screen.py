"""Colours, boxes, bars and live lines for the terminal. Standard library only."""
import os
import re
import shutil
import sys
import threading
import time
import unicodedata

WAVES = ("▂▅▃", "▃▇▅", "▅▅▇", "▇▃▅", "▅▂▃", "▃▃▂")  # the sign of MertVox at work: a small moving sound wave
LEVELS = " ▁▂▃▄▅▆▇█"
STYLES = {"bold": "1", "dim": "2", "red": "31", "green": "32", "yellow": "33", "violet": "38;5;141", "pink": "38;5;212"}
LOGO = (99, 99, 105, 105, 141, 141, 177, 177, 213, 212, 212, 211)  # violet to pink, for the wave on the first screen
CODE = re.compile(r"\033\[[0-9;?]*[A-Za-z]")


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


def code(text, number, stream=None):
    return text if "NO_COLOR" in os.environ or not text or not understands_codes(stream or sys.stdout) else f"\033[{number}m{text}\033[0m"


def paint(text, *styles, stream=None):
    return code(text, ";".join(STYLES[style] for style in styles), stream)


def columns(most=100):
    """Columns to draw in: never the last one, where some terminals already start a new line."""
    return min(most, max(40, shutil.get_terminal_size((100, 24)).columns - 1))


# Text that knows its width on the screen


def size(character):
    return 0 if unicodedata.combining(character) else 2 if unicodedata.east_asian_width(character) in "WF" else 1


def width(text):
    return sum(map(size, CODE.sub("", text)))


def wrap(text, most):
    """Lines of at most `most` columns, broken between words; inside a word only if it fills a whole line, as in Chinese or Japanese."""
    lines = []
    for line in text.split("\n"):
        while width(line) > most:
            at = used = 0
            while used + size(line[at]) <= most:
                used += size(line[at])
                at += 1
            space = line.rfind(" ", 1, at + 1)
            at = space if space > 0 else at
            lines.append(line[:at].rstrip())
            line = line[at:].lstrip()
        lines.append(line)
    return lines


def cut(text, most):
    """Shorten a text to `most` columns; colour codes take no place and are kept."""
    if width(text) <= most:
        return text
    kept, used, at = [], 0, 0
    while at < len(text):
        found = CODE.match(text, at)
        if found:
            kept.append(found.group())
            at = found.end()
            continue
        if used <= most - 1:
            used += size(text[at])
            kept.append(text[at] if used <= most - 1 else "…")
        at += 1
    return "".join(kept)


def fit(text, most, side="left"):
    """Cut or fill a text to exactly `most` columns."""
    text = cut(text, most)
    space = most - width(text)
    before = {"left": 0, "right": space, "middle": space // 2}[side]
    return " " * before + text + " " * (space - before)


def short_path(path, most=1000):
    """A folder the way people write it: ~/Desktop/output. If there is too little room, its end is kept."""
    path, home = str(path), os.path.expanduser("~")
    path = "~" + path[len(home):] if path == home or path.startswith(home + os.sep) else path
    while width(path) > most:
        path = "…" + path[2:]
    return path


def clock(seconds):
    """4 s, 1 min 20 s"""
    seconds = int(seconds)
    return f"{seconds} s" if seconds < 60 else f"{seconds // 60} min {seconds % 60} s" if seconds < 3600 else f"{seconds // 3600} h {seconds % 3600 // 60} min"


# Drawings


def box(title, lines, color="violet", most=None):
    """A frame with the title in its upper line."""
    inner = min(columns(most or 100) - 2, max(width(line) for line in [title, *lines]) + 4)
    title = cut(title, inner - 4)
    print("\n" + paint("╭─ ", color) + paint(title, "bold") + paint(" " + "─" * (inner - width(title) - 3) + "╮", color))
    for line in lines:
        print(paint("│", color) + "  " + fit(line, inner - 4) + "  " + paint("│", color))
    print(paint("╰" + "─" * inner + "╯", color), flush=True)


def first_screen(title, left, right):
    """The box at the start: who and where on the left, in the middle of its half; help on the right. Below each other if there is little room.
    left: lines. right: groups (heading, lines)."""
    room = columns()
    side = paint("│", "violet")
    print("\n" + paint("╭─── ", "violet") + paint(title, "bold") + paint(" " + "─" * (room - width(title) - 7) + "╮", "violet"))
    if room < 84:
        for line in left:
            print(f"{side} {fit(line, room - 4, 'middle')} {side}")
        for heading, lines in right[:1]:
            for line in ["", paint(heading, "violet", "bold"), *lines]:
                print(f"{side}  {fit(line, room - 6)}  {side}")
    else:
        first = max(36, room * 2 // 5)
        second = room - first - 7
        rows = []
        for number, (heading, lines) in enumerate(right):
            rows += [paint("─" * second, "dim")] * bool(number) + [paint(heading, "violet", "bold"), *lines]
        high = max(len(left), len(rows))
        left = [""] * ((high - len(left)) // 2) + left
        for a, b in zip([*left, *[""] * (high - len(left))], [*rows, *[""] * (high - len(rows))]):
            print(f"{side} {fit(a, first, 'middle')} {paint('│', 'dim')} {fit(b, second)} {side}")
    print(paint("╰" + "─" * (room - 2) + "╯", "violet"), flush=True)


def bar(share, most, color="violet", stream=None):
    """━━━━━━━╸─────"""
    full = min(1.0, max(0.0, share)) * most
    whole = int(full)
    half = "╸" if full - whole >= 0.5 else ""
    return paint("━" * whole + half, color, stream=stream) + paint("─" * (most - whole - len(half)), "dim", stream=stream)


def sound_wave(wave, most):
    """The loudness of a recording as one line of blocks; the pauses can be seen."""
    import numpy as np

    wave = np.asarray(wave, np.float32)
    parts = np.array_split(wave, max(1, min(most, len(wave))))
    loud = np.array([np.sqrt((part**2).mean()) for part in parts])
    if loud.max() <= 0:
        return LEVELS[1] * len(parts)
    return "".join(LEVELS[1 + int(round(7 * min(1.0, level)))] for level in (loud / np.percentile(loud, 95)) ** 0.7)


class Live:
    """Draws a few lines again and again until the work is done: `with Live(lines): ...`

    lines: a function (state, turn) that returns the lines; state is "going", "done" or "failed", turn counts the drawings.
    What it returns for "done" or "failed" stays on the screen. Without a terminal only that is printed."""

    def __init__(self, lines, stream=None):
        self.lines = lines
        self.stream = stream or sys.stdout  # kept, because the work inside may send sys.stdout to a log file
        self.moving = understands_codes(self.stream)
        self.end, self.drawn = threading.Event(), 0

    def _draw(self, state, turn=0):
        room = shutil.get_terminal_size((100, 24)).columns - 1
        lines = [cut(line, room) for line in self.lines(state, turn)]
        if self.moving:
            back = f"\033[{self.drawn}A" if self.drawn else ""
            self.stream.write(back + "\r" + "".join(f"\033[K{line}\n" for line in lines) + "\033[J")
            self.drawn = len(lines)
        else:
            self.stream.writelines(line + "\n" for line in lines)
        self.stream.flush()

    def _run(self):
        turn = 0
        while not self.end.wait(0.12):
            turn += 1
            self._draw("going", turn)

    def __enter__(self):
        if self.moving:
            self.stream.write("\033[?25l")  # no cursor while the lines move
            self._draw("going")
            self.thread = threading.Thread(target=self._run, daemon=True)
            self.thread.start()
        return self

    def __exit__(self, kind, value, trace):
        self.end.set()
        if self.moving:
            self.thread.join()
        try:
            self._draw("failed" if kind else "done")
        finally:
            if self.moving:
                self.stream.write("\033[?25h")
                self.stream.flush()
        return False
