"""Tests of the terminal studio with a small stand-in for the voice engine: python -m unittest discover -s tests"""
import contextlib
import io
import json
import re
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

from mertvox import studio
from mertvox.catalog import OWN_VOICES, check_input, voices
from mertvox.clean import shorten_pauses
from mertvox.screen import fit, width

ROOT = Path(__file__).parents[1]


class SmallEngine:
    sample_rate = 48000

    def __init__(self, lang, adapter):
        self.lang, self.adapter, self.calls = lang, adapter, []

    def say(self, text, voice, seed, cleaned=None):
        self.calls.append((text, voice, seed, cleaned, self.lang))
        print("noise from a library")
        if text == "stop":
            raise KeyboardInterrupt
        return np.zeros(48000 * (5 if seed == 2 else 1), np.float32)


class StudioTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name)
        for patch in (mock.patch.object(studio, "player", return_value=["true"]), mock.patch.object(studio, "open_folder"),
                      mock.patch.dict("os.environ", {"LC_ALL": "en_US.UTF-8"})):
            patch.start()
            self.addCleanup(patch.stop)
        self.built = []
        self.studio = self.new()

    def new(self):
        def build(lang, adapter):
            self.built.append((lang, adapter))
            return SmallEngine(lang, adapter)

        made = studio.Studio(self.home / "settings", build)
        made.settings["out"] = str(self.home / "output")
        self.addCleanup(lambda: made.log and made.log.close())
        self.addCleanup(made.stop)
        return made

    def do(self, *lines):
        shown = io.StringIO()
        with contextlib.redirect_stdout(shown):
            self.going = [self.studio.handle(line) for line in lines][-1]
        return shown.getvalue()

    def test_reads_a_text_and_marks_a_broken_take(self):
        shown = self.do("Hello there.")
        self.assertEqual([call[1:] for call in self.studio.engine.calls], [("en", seed, None, "en") for seed in (1, 2, 3)])
        self.assertEqual(sorted(p.name for p in self.studio.folder.iterdir()), ["take-1.wav", "take-2.wav", "take-3.wav", "text.txt"])
        self.assertEqual(shown.count("may be broken"), 1)
        self.assertNotIn("noise from a library", shown)

    def test_again_makes_new_takes_in_the_same_folder(self):
        self.do("/takes 2", "Hello there.")
        folder = self.studio.folder
        self.do("/again")
        self.assertEqual((self.studio.folder, list(self.studio.lengths)), (folder, [1, 2, 3, 4]))

    def test_language_chooses_its_voice_and_keeps_the_engine_when_it_can(self):
        self.do("/takes 1", "Hello.", "/lang tr", "Merhaba.", "/lang Deutsch", "Hallo.")
        self.assertEqual(self.built, [("en", None), ("de", None)])  # English and Turkish share their weights
        self.assertEqual(self.studio.engine.calls, [("Hallo.", "de", 1, None, "de")])

    def test_voice_by_number_name_and_file(self):
        self.do("/lang tr", "/voice 1")
        self.assertEqual(self.studio.voice, "narrator")
        self.do("/voice joy")
        self.assertEqual(self.studio.voice, "joy")
        own = self.home / "my voice.wav"
        own.write_bytes(b"")
        self.do("/voice " + str(own).replace(" ", "\\ "))
        self.assertEqual(self.studio.voice, str(own.resolve()))
        self.assertIn("Did you mean joy?", self.do("/voice joyy"))
        self.assertEqual(self.studio.voice, str(own.resolve()))

    def test_every_voice_and_language_can_be_chosen(self):
        for name in voices():
            self.do(f"/voice {name}")
            self.assertEqual(self.studio.voice, name)
        for code, own_name in OWN_VOICES.items():
            self.do(f"/lang {own_name}")
            self.assertEqual(self.studio.settings["lang"], code)
            check_input(studio.EXAMPLES[code], code)

    def test_settings_are_kept_and_wrong_ones_refused(self):
        self.do("/lang es", "/set clean off", "/takes 5")
        self.assertIn("1 to 12", self.do("/takes 99"))
        self.assertIn("auto, on, off", self.do("/set clean maybe"))
        self.assertIn("Unknown setting", self.do("/set color red"))
        again = self.new().settings
        self.assertEqual((again["lang"], again["clean"], again["takes"]), ("es", "off", 5))
        saved = self.home / "settings/settings.json"
        saved.write_text(json.dumps({"lang": "xx", "takes": "many", "voice": "/gone.wav"}))
        self.assertEqual((self.new().settings["lang"], self.new().settings["takes"]), ("en", 3))

    def test_mistakes_do_not_end_the_studio(self):
        for line, answer in {"/hepl": "/help", "/play": "Nothing was read", "/again": "Nothing was read", "/file nothing.txt": "Cannot read",
                             "x" * 601: "601 characters", "stop": "Stopped", "/hear nobody": "Unknown voice", "/lang xx": "Unknown language"}.items():
            self.assertIn(answer, self.do(line))
            self.assertTrue(self.going)
        self.do("Hello.")
        self.assertIn("no take '9'", self.do("/play 9"))
        self.do("/quit")
        self.assertFalse(self.going)

    def test_lists_and_text_file(self):
        story = self.home / "story.txt"
        story.write_text("One.\nTwo.\n", encoding="utf-8")
        self.do(f"/file {story}")
        self.assertEqual(self.studio.text, "One.\nTwo.")
        shown = self.do("/help", "/voice", "/lang", "/set", "/play", "/stop", "/open", "/hear joy")
        for name in [*voices(), *studio.COMMANDS, *studio.SETTINGS]:
            self.assertIn(name, shown)

    def test_box_columns_line_up_in_every_script(self):
        for text in [*OWN_VOICES.values(), *studio.EXAMPLES.values(), "e\u0301" * 30]:
            for size in (4, 12, 80):
                self.assertEqual(width(fit(text, size)), size)


class PauseTest(unittest.TestCase):
    def test_only_long_pauses_get_shorter_and_speech_stays(self):
        rate = 48000
        speech = (0.5 * np.sin(2 * np.pi * 150 * np.arange(rate) / rate)).astype(np.float32)
        wave = np.concatenate([speech, np.zeros(int(1.5 * rate), np.float32), speech, np.zeros(int(0.3 * rate), np.float32), speech])
        short = shorten_pauses(wave, rate, 0.5)
        self.assertAlmostEqual((len(wave) - len(short)) / rate, 0.9, delta=0.05)
        self.assertTrue(np.array_equal(short[:rate], speech))
        self.assertTrue(np.array_equal(short[-int(2.3 * rate):], wave[-int(2.3 * rate):]))
        self.assertTrue(np.array_equal(shorten_pauses(wave, rate, 2.0), wave))


class GuideTest(unittest.TestCase):
    """Every translation must hold the same commands and links as the English guide."""

    @staticmethod
    def fixed_parts(path):
        text = path.read_text(encoding="utf-8")
        commands = [re.sub(r'"[^"]*"|--lang \w+', "", block) for block in re.findall(r"```bash\n(.*?)```", text, re.S)]
        slash = sorted(set(re.findall(r'(?:`|<code dir="ltr">)(/[a-z]+)', text)))
        return commands, slash, len(re.findall(r"^## ", text, re.M)), len(re.findall(r"^\|", text, re.M))

    def test_twelve_guides_agree(self):
        guides = {path.stem: path for path in (ROOT / "guides").glob("*.md")}
        self.assertEqual(set(guides), set(OWN_VOICES))
        english = self.fixed_parts(guides["en"])
        self.assertEqual(english[1], sorted(f"/{name}" for name in studio.COMMANDS))
        for code, path in guides.items():
            self.assertEqual(self.fixed_parts(path), english, code)

    def test_links_to_files_exist(self):
        for path in [*ROOT.glob("*.md"), *(ROOT / "guides").glob("*.md")]:
            for link in re.findall(r"\]\((?!https?://|#)([^)#]+)", path.read_text(encoding="utf-8")):
                self.assertTrue((path.parent / link).exists(), f"{path.name}: {link}")


if __name__ == "__main__":
    unittest.main()
