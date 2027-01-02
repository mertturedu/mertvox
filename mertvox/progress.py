"""What is shown while the program works: the download, the loading and the takes, with their real progress."""
import contextlib
import os
import re
import time

from .catalog import base_language
from .screen import WAVES, Live, bar, clock, columns, fit, paint

# Seconds of speech per letter: the middle of three short readings per language. Only for the bars; the real length is known when a take ends.
LETTER = {"tr": 0.07, "en": 0.10, "es": 0.06, "pt": 0.11, "de": 0.09, "fr": 0.12, "it": 0.10, "ru": 0.13, "ar": 0.14, "ja": 0.18, "zh": 0.30, "id": 0.11}
GB = 1e9


def expected(text, lang):
    """About how many seconds a reading will last."""
    return max(1.0, len(re.findall(r"\w", text)) * LETTER.get(base_language(lang), 0.10) + 0.35 * len(re.findall(r"[.!?…。！？؟]", text)))


class Step:
    """One line with a name, a bar if the amount of work is known, and the time: `with Step("Loading the voice") as step: step(done, total)`"""

    def __init__(self, name, unit=None, stream=None):
        """unit="GB": done and total are bytes and are shown."""
        self.name, self.unit, self.stream = name, unit, stream
        self.done = self.total = 0
        self.before = None  # what was there at the start, for example of a download that continues

    def __call__(self, done, total):
        if self.before is None:
            self.before, self.first = done, time.monotonic()
        self.done, self.total = done, total

    def _lines(self, state, turn):
        took = time.monotonic() - self.start
        if state != "going":
            mark = paint("✓", "green", "bold", stream=self.stream) if state == "done" else paint("✗", "red", "bold", stream=self.stream)
            amount = f"  {self.total / GB:.1f} GB" if self.unit and self.total else ""
            return [f"  {mark} {fit(self.name, 26)}{paint(f'{clock(took)}{amount}', 'dim', stream=self.stream)}"]
        line = f"{paint(WAVES[turn % len(WAVES)], 'violet', stream=self.stream)} {fit(self.name, 26)}"
        if self.total:
            share = min(1.0, self.done / self.total)
            line += f"{bar(share, min(32, columns() // 3), stream=self.stream)} {share:4.0%}"
        about = [clock(took)]
        if self.unit and self.total:
            about = [f"{self.done / GB:.1f} of {self.total / GB:.1f} GB"]
            speed = (self.done - self.before) / max(0.5, time.monotonic() - self.first)
            if speed > 1e4 and took > 3:
                about += [f"{speed / 1e6:.0f} MB/s" if speed > 1e6 else f"{speed / 1e3:.0f} kB/s", f"about {clock((self.total - self.done) / speed)} left"]
        return [line + "  " + paint(" · ".join(about), "dim", stream=self.stream)]

    def __enter__(self):
        self.start = time.monotonic()
        self.live = Live(self._lines, self.stream)
        self.stream = self.live.stream
        self.live.__enter__()
        return self

    def __exit__(self, *error):
        return self.live.__exit__(*error)


class Reading:
    """One bar per take. Give it to `engine.takes(..., progress=reading)`, which calls reading(seed, seconds of speech made so far, state)."""

    SPEAKING = 0.7  # share of the time until the words are ready; then the takes are turned into sound, one after the other

    def __init__(self, text, lang, seeds, name="Take", stream=None):
        self.length = expected(text, lang)
        self.takes = {seed: [0.0, "waiting"] for seed in seeds}
        self.name, self.stream = name, stream

    def __call__(self, seed, seconds, state):
        """state: "speaking", "ended" (the words are ready) or "done" (the sound is ready)"""
        self.takes[seed] = [seconds, state]

    def share(self, seed):
        seconds, state = self.takes[seed]
        if state in ("ended", "done"):
            return 1.0 if state == "done" else self.SPEAKING
        made = max(0.0, seconds / self.length)
        return self.SPEAKING * (made if made <= 0.8 else 1 - 0.16 / made)  # longer than expected: slower and slower, never back and never full

    def _lines(self, state, turn):
        if state == "done":  # the studio shows the takes themselves
            return []
        took = time.monotonic() - self.start
        lines = []
        for seed, (seconds, now) in self.takes.items():
            share = self.share(seed)
            mark = paint("✓", "green", "bold", stream=self.stream) if now == "done" else " "
            drawn = bar(share, min(40, columns() // 2), "green" if now == "done" else "violet", self.stream)
            about = f"{share:4.0%}  {seconds:4.1f} s of speech" if seconds else ""
            lines.append(f"  {mark} {self.name} {seed:<3} {drawn} {paint(about, 'dim', stream=self.stream)}")
        if state == "failed":
            return []
        part = sum(map(self.share, self.takes)) / len(self.takes)
        about = [clock(took)] + ([f"about {clock(took * (1 - part) / part + 1)} left"] if part > 0.08 and took > 1 else [])
        lines.append(f"{paint(WAVES[turn % len(WAVES)], 'violet', stream=self.stream)} {paint('Reading…', 'violet', stream=self.stream)} "
                     + paint(f"({' · '.join(about)} · ctrl-c to stop)", "dim", stream=self.stream))
        return lines

    def __enter__(self):
        self.start = time.monotonic()
        self.live = Live(self._lines, self.stream)
        self.stream = self.live.stream
        self.live.__enter__()
        return self

    def __exit__(self, *error):
        self.took = time.monotonic() - self.start
        return self.live.__exit__(*error)


def start_engine(lang, adapter=None, device=None, quiet=contextlib.nullcontext, stream=None, voice=None):
    """Start PyTorch, get the model if it is not here yet, and load it, each with its progress. quiet: where the libraries may write."""
    with Step("Starting PyTorch", stream=stream), quiet():
        from .engine import MertVox, local_model, model_folder
    if local_model()[1] and not os.environ.get("MERTVOX_MODEL"):
        with Step("Downloading the model", "GB", stream) as step, quiet():
            model_folder(step)
    with Step("Loading the voice model", "GB", stream) as step, quiet():
        return MertVox(lang, device=device, adapter=adapter, progress=step, voice=voice)
