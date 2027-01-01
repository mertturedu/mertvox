"""The input line, the lists, the bars and the first start, with pretend keys: python -m unittest discover -s tests"""
import contextlib
import io
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

import numpy as np
from prompt_toolkit.input import create_pipe_input
from prompt_toolkit.output import DummyOutput

from mertvox import first, progress, screen, studio
from mertvox.ask import Line, pick
from mertvox.engine import _reporter

UP, DOWN, ENTER, ESCAPE, CTRL_C, CTRL_D = "\x1b[A", "\x1b[B", "\r", "\x1b", "\x03", "\x04"


class AskTest(unittest.TestCase):
    def line(self, *typed, line=None):
        """What `ask` returns for each group of keys."""
        home = tempfile.TemporaryDirectory()
        self.addCleanup(home.cleanup)
        made = studio.Studio(Path(home.name))
        made.settings["lang"] = "tr"
        found = []
        with create_pipe_input() as keys:
            line = line or Line(Path(home.name) / "history.txt", made.options, made.status, lambda: "Try this")
            line.terminal = {"input": keys, "output": DummyOutput()}
            for part in typed:
                timer = threading.Timer(0.1, keys.send_text, [part])  # like a person: after the line and its history are there
                timer.start()
                try:
                    found.append(line.ask())
                except (EOFError, KeyboardInterrupt) as error:
                    found.append(type(error))
        return found

    def test_texts_and_history(self):
        self.assertEqual(self.line("Merhaba şapka 日本" + ENTER, UP + ENTER), ["Merhaba şapka 日本"] * 2)
        self.assertEqual(self.line("\x1b[200~One.\nTwo.\x1b[201~" + ENTER), ["One.\nTwo."])  # pasted lines are one text

    def test_menu_completes_commands(self):
        self.assertEqual(self.line("/vo" + ENTER), ["/voice"])
        self.assertEqual(self.line("/" + DOWN + ENTER), ["/lang"])
        self.assertEqual(self.line("/voice jo" + ENTER), ["/voice joy"])
        self.assertEqual(self.line("/lang\t" + "es" + ENTER), ["/lang es"])
        self.assertEqual(self.line("/set autoplay " + DOWN + ENTER), ["/set autoplay off"])
        self.assertEqual(self.line("/fi" + ENTER + "story.txt" + ENTER), ["/file story.txt"])  # it needs a name, so it stays open
        self.assertEqual(self.line("/voice my voice.wav" + ENTER), ["/voice my voice.wav"])

    def test_ways_to_leave(self):
        self.assertEqual(self.line(CTRL_D), [EOFError])
        self.assertEqual(self.line(CTRL_C, CTRL_C), [KeyboardInterrupt, EOFError])
        self.assertEqual(self.line("half a text" + CTRL_C + "Hello." + ENTER), ["Hello."])

    def test_lists(self):
        heard = []
        for typed, answer in ((ENTER, 1), (DOWN + ENTER, 2), (UP + UP + ENTER, 29), (CTRL_C, None), ("q", None), (DOWN + " " + ENTER, 2)):
            with create_pipe_input() as keys:
                keys.send_text(typed)
                self.assertEqual(pick("Numbers", list(map(str, range(30))), 1, heard.append, terminal={"input": keys, "output": DummyOutput()}), answer, typed)
        self.assertEqual(heard, [2])

    def test_choosing_in_the_studio(self):
        home = tempfile.TemporaryDirectory()
        self.addCleanup(home.cleanup)
        made = studio.Studio(Path(home.name))
        made.line = object()  # a real terminal
        with contextlib.redirect_stdout(io.StringIO()), mock.patch("mertvox.ask.pick") as chosen:
            chosen.return_value = 1
            made.handle("/lang")
            self.assertEqual(made.settings["lang"], list(studio.OWN_VOICES)[1])
            made.handle("/voice")
            self.assertEqual(made.voice, made.voice_list()[1])
            chosen.side_effect = [list(studio.SETTINGS).index("takes"), 5]
            made.handle("/set")
            self.assertEqual(made.settings["takes"], 6)
            chosen.side_effect = [None]
            made.handle("/voice")
            self.assertEqual(made.voice, made.voice_list()[1])


class DrawingTest(unittest.TestCase):
    def test_colours_take_no_place(self):
        text = "\033[1mGül\033[0m 日本"
        self.assertEqual(screen.width(text), 8)
        self.assertLessEqual(screen.width(screen.cut(text, 6)), 6)
        self.assertEqual(screen.short_path("/very/long/way/to/output", 10), "…to/output")
        self.assertEqual(screen.fit("ab", 6, "middle"), "  ab  ")

    def test_long_texts_break_between_words(self):
        self.assertEqual(screen.wrap("one two three four", 9), ["one two", "three", "four"])
        self.assertEqual(screen.wrap("one two\n\nthree", 20), ["one two", "", "three"])
        self.assertEqual(screen.wrap("昔々あるところに", 6), ["昔々あ", "るとこ", "ろに"])
        text = "I still have the tape. Your grandpa's laughing at something, way off camera. " * 4
        self.assertTrue(all(screen.width(line) <= 40 for line in screen.wrap(text, 40)))
        self.assertEqual(" ".join(screen.wrap(text, 40)).split(), text.split())

    def test_first_screen_lines_up(self):
        for room in (40, 70, 84, 130):
            shown = io.StringIO()
            with contextlib.redirect_stdout(shown), mock.patch("shutil.get_terminal_size", return_value=mock.Mock(columns=room)):
                screen.first_screen("MertVox", ["Hello!", "日本語 · ja"], [("First steps", ["one", "x" * 90]), ("Last texts", ["Türkçe", "العربية"])])
            self.assertEqual({screen.width(line) for line in shown.getvalue().splitlines() if line}, {min(100, max(40, room - 1))}, room)

    def test_wave_shows_the_pauses(self):
        sound = np.sin(np.arange(48000) / 9).astype(np.float32)
        drawn = screen.sound_wave(np.concatenate([sound, np.zeros(48000, np.float32), sound]), 30)
        self.assertEqual((len(drawn), drawn[15], drawn[5]), (30, "▁", "█"))
        self.assertEqual(screen.sound_wave(np.zeros(100), 5), "▁" * 5)

    def test_bars_only_grow_and_end_full(self):
        reading = progress.Reading("Bir iki üç dört beş altı yedi.", "tr", [1, 2])
        reading.start = time.monotonic() - 3
        shares = []
        for seconds in range(40):
            reading(1, float(seconds), "speaking")
            shares.append(reading.share(1))
            self.assertEqual(len(reading._lines("going", seconds)), 3)
        self.assertEqual(shares, sorted(shares))
        self.assertLess(shares[-1], reading.SPEAKING)
        reading(1, 39.0, "ended")
        self.assertGreater(reading.share(1), shares[-1])
        reading(1, 39.0, "done")
        self.assertEqual(reading.share(1), 1)

    def test_without_a_terminal_only_the_result_is_printed(self):
        shown = io.StringIO()
        with progress.Step("Downloading the model", "GB", shown) as step:
            for done in range(0, 51):
                step(done * 10**8, 51 * 10**8)
        self.assertEqual(shown.getvalue().count("\n"), 1)
        self.assertIn("✓ Downloading the model", shown.getvalue())
        self.assertNotIn("\033", shown.getvalue())
        with contextlib.suppress(OSError), progress.Step("Downloading the model", stream=shown):
            raise OSError
        self.assertIn("✗", shown.getvalue())

    def test_lines_are_drawn_over_each_other_in_a_terminal(self):
        shown = io.StringIO()
        with mock.patch.object(screen, "understands_codes", return_value=True):
            with progress.Step("Loading", "GB", shown) as step:
                step(1e9, 4e9)
                time.sleep(0.3)
        self.assertIn("25%", shown.getvalue())
        self.assertIn("1.0 of 4.0 GB", shown.getvalue())
        self.assertIn("\033[1A", shown.getvalue())
        self.assertTrue(shown.getvalue().endswith("\033[?25h"))  # the cursor is back


class FirstStartTest(unittest.TestCase):
    def test_download_reports_only_the_bytes_of_the_files(self):
        seen = []
        Bytes = _reporter(lambda done, total: seen.append((done, total)))
        network = Bytes(total=0, initial=0, unit="B", desc="Downloading bytes")
        files = Bytes(total=0, initial=0, unit="B", desc="Reconstructing (incomplete total...)")
        files.total += 100
        files.update(40)
        network.update(7)
        files.update(60)
        files.set_description("ready")
        self.assertEqual(list(Bytes(["a", "b"], total=2, desc="Fetching 2 files")), ["a", "b"])
        self.assertEqual(seen, [(40, 100), (100, 100)])

    def start(self, chosen, states):
        """Run the first start with pretend answers of Hugging Face. Returns its result and what it did."""
        did = []
        with mock.patch("mertvox.engine.local_model", return_value=(None, ["base/model.safetensors"])), mock.patch.dict("os.environ"), \
                mock.patch("mertvox.ask.pick", return_value=chosen), mock.patch.object(first, "access", side_effect=states), \
                mock.patch("huggingface_hub.interpreter_login", side_effect=lambda **_: did.append("login")), \
                mock.patch.object(first.webbrowser, "open", side_effect=lambda page: did.append("page")), mock.patch.object(first.time, "sleep"), \
                mock.patch("mertvox.engine.model_folder", side_effect=lambda step: did.append("download")), contextlib.redirect_stdout(io.StringIO()) as shown:
            __import__("os").environ.pop("MERTVOX_MODEL", None)
            return first.first_start(), did, shown.getvalue()

    def test_first_start(self):
        self.assertEqual(self.start(0, ["open"])[:2], (True, ["download"]))
        self.assertEqual(self.start(0, ["login", "closed", "closed", "closed", "open", "open"])[:2], (True, ["login", "page", "download"]))
        self.assertEqual(self.start(1, [])[:2], (False, []))
        ready, did, shown = self.start(0, ["offline"])
        self.assertEqual((ready, did), (False, []))
        self.assertIn("internet", shown)


if __name__ == "__main__":
    unittest.main()
