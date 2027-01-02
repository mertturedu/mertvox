"""The whole way from text to wav file, the commands and the doctor, with a tiny random model: no download, no graphics card."""
import contextlib
import io
import os
import subprocess
import sys
import tempfile
import unittest
import warnings
from pathlib import Path
from unittest import mock

import numpy as np
import soundfile as sf
import torch
from small_model import make

from mertvox import doctor, engine

warnings.filterwarnings("ignore", category=FutureWarning)
TEXT = "Babaannemin şapkası hâlâ bende."


class SmallModelTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.addClassCleanup(folder.cleanup)
        cls.home = Path(folder.name).resolve()
        cls.model = cls.home / "model çğ"
        with contextlib.redirect_stderr(io.StringIO()):
            make(cls.model)
        cls.settings = {"MERTVOX_MODEL": str(cls.model), "MERTVOX_DEVICE": "cpu", "XDG_CONFIG_HOME": str(cls.home / "config"),
                        "HF_HUB_OFFLINE": "1", "PYTHONWARNINGS": "ignore"}

    def command(self, *words, stdin=b"", code=0):
        """Run mertvox as its own process, with the old code page that Windows uses for pipes."""
        done = subprocess.run([sys.executable, "-m", "mertvox.cli", *words], input=stdin, capture_output=True, timeout=300, cwd=self.home,
                              env={**os.environ, **self.settings, "PYTHONIOENCODING": "cp1252", "PYTHONPATH": str(Path(__file__).parents[1])})
        shown, errors = done.stdout.decode("utf-8"), done.stderr.decode("utf-8", "replace")
        self.assertEqual(done.returncode, code, shown + errors)
        return shown + errors

    def test_say_writes_takes_and_repeats_a_seed(self):
        out = self.home / "çıktı klasörü 日本"
        for way, text, stdin in (("a", TEXT, b""), ("b", "-", b"\xef\xbb\xbf" + TEXT.encode() + b"\r\n"), ("c", "-", TEXT.encode("utf-16"))):
            shown = self.command("say", text, "--lang", "tr", "--takes", "2", "--out", str(out / way), stdin=stdin)
            self.assertIn(str(out / way / "tr-default-2.wav"), shown)
        first, rate = sf.read(out / "a/tr-default-1.wav")
        self.assertEqual(rate, 48000)
        self.assertGreater(len(first), 4800)
        self.assertAlmostEqual(np.abs(first).max(), 0.85, delta=0.1)
        for way in "bc":
            self.assertTrue(np.array_equal(first, sf.read(out / way / "tr-default-1.wav")[0]), way)
        self.assertFalse(np.array_equal(first, sf.read(out / "a/tr-default-2.wav")[0]))

    def test_mistakes_get_a_plain_answer(self):
        self.assertIn("not in UTF-8", self.command("say", "-", stdin=TEXT.encode("cp1254"), code=2))
        self.assertIn("unknown language 'xx'", self.command("say", "Hello.", "--lang", "xx", code=2))
        with mock.patch.dict(self.settings, {"MERTVOX_MODEL": str(self.home)}):
            self.assertIn("is not a complete model folder", self.command("say", "Hello.", code=1))

    def test_trouble_with_some_takes(self):
        """Too little memory: smaller groups. A take that fills the cache: None, and the others are kept."""
        with mock.patch.dict(os.environ, {**self.settings, "MERTVOX_DEVICE": ""}), contextlib.redirect_stderr(io.StringIO()):
            with mock.patch.object(torch.cuda, "is_available", return_value=False), mock.patch.object(torch.backends.mps, "is_available", return_value=False):
                reader = engine.MertVox("tr")
            expected, read, groups = reader.takes(TEXT, None, [1, 2, 3]), reader.fast.read, []

            def small(text, path, seeds, *rest):
                groups.append(len(seeds))
                if len(seeds) > 1:
                    raise RuntimeError("MPS backend out of memory")
                return read(text, path, seeds, *rest) if seeds[0] != 2 else [None]

            with mock.patch.object(reader.fast, "read", small):
                found = reader.takes(TEXT, None, [1, 2, 3])
                with self.assertRaisesRegex(ValueError, "KV cache is full"):
                    reader.say(TEXT, seed=2)
        self.assertEqual(groups[:5], [3, 1, 2, 1, 1])
        self.assertIsNone(found[1])
        for i in (0, 2):
            self.assertEqual(len(found[i]), len(expected[i]))

    def test_progress_is_reported_until_the_end(self):
        loaded, heard = [], {}
        with mock.patch.dict(os.environ, self.settings), contextlib.redirect_stderr(io.StringIO()):
            reader = engine.MertVox("tr", progress=lambda done, total: loaded.append(done / total))
            waves = reader.takes(TEXT, None, [5, 9], progress=lambda seed, seconds, state: heard.setdefault(seed, []).append((seconds, state)))
        self.assertEqual(loaded, sorted(loaded))
        self.assertGreater(loaded[-1], 0.9)
        self.assertEqual(sorted(heard), [5, 9])
        for seed, wave in zip([5, 9], waves):
            self.assertEqual([state for _, state in heard[seed]][-1], "done")
            self.assertIn("speaking", [state for _, state in heard[seed]])
            self.assertGreaterEqual(heard[seed][-1][0], len(wave) / reader.sample_rate - 0.2)  # silence at both ends is cut later

    def test_lists_and_check(self):
        self.assertIn("narrator", self.command("voices"))
        shown = self.command("check", code=1)  # noise is not ten seconds of speech
        self.assertIn("FAILED", shown)

    def test_studio_through_a_pipe(self):
        lines = ["/lang tr", "/takes 2", "/set autoplay off", "/set out kayıtlar", TEXT, "/quit"]
        shown = self.command(stdin="\n".join(lines).encode())
        self.assertIn("MertVox Studio", shown)
        self.assertIn("● Ready", shown)
        self.assertEqual(len(list((self.home / "kayıtlar").glob("*/take-*.wav"))), 2)

    def test_adapter_and_cleaner(self):
        with mock.patch.dict(os.environ, self.settings), contextlib.redirect_stderr(io.StringIO()):
            plain, adapted = engine.MertVox("de"), engine.MertVox("tr")
            self.assertEqual(plain.fast.device, "cpu")
            self.assertFalse(np.array_equal(*(one.say("hallo", "narrator", cleaned=False) for one in (plain, adapted))))
            clean, raw = plain.say("hallo", seed=3), plain.say("hallo", seed=3, cleaned=False)
            package = engine.MertVox("de", original=True)
            original = package.say("hallo", seed=3, cleaned=False)
        self.assertEqual(package.model.tts_model.config.dtype, "float32")  # some processors stop at bfloat16
        self.assertLess(abs(len(original) - len(raw)), 15400)  # the same number of steps, or two more or less
        self.assertEqual(clean.dtype, np.float32)
        self.assertFalse(np.array_equal(clean, raw))


    def test_a_voice_with_its_own_weights(self):
        """varen has a file of its own: it is used for Turkish with varen only, and the other voices stay as they were."""
        with mock.patch.dict(os.environ, self.settings), contextlib.redirect_stderr(io.StringIO()):
            for original in (False, True):
                reader = engine.MertVox("tr", original=original)
                before = reader.say(TEXT, "savrin")
                varen = reader.say(TEXT, "varen")
                self.assertEqual(reader.files, ["mertvox-turkish.safetensors", "mertvox-varen.safetensors"])
                self.assertTrue(np.array_equal(varen, engine.MertVox("tr", original=original, voice="varen").say(TEXT, "varen")))
                self.assertTrue(np.array_equal(before, reader.say(TEXT, "savrin")))
                self.assertEqual(reader.files, ["mertvox-turkish.safetensors"])
        self.assertEqual(engine.adapters("en", None, "varen"), ["mertvox-turkish.safetensors"])
        self.assertEqual(engine.adapters("tr", "my.safetensors", "varen"), ["mertvox-turkish.safetensors", "my.safetensors"])

    def test_a_missing_voice_file_is_no_reason_to_stop(self):
        """Somebody who downloaded the model before version 0.9.0 and has no connection now."""
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder, contextlib.redirect_stderr(io.StringIO()) as shown:
            make(folder)
            (Path(folder) / "mertvox-varen.safetensors").unlink()
            with mock.patch.dict(os.environ, {**self.settings, "MERTVOX_MODEL": folder}):
                reader = engine.MertVox("tr", voice="varen")
                self.assertGreater(len(reader.say(TEXT, "varen")), 4800)
        self.assertEqual(shown.getvalue().count("run: mertvox setup"), 1)


class DoctorTest(unittest.TestCase):
    def report(self, check):
        return {name: (state, text, fix) for state, name, text, fix in check()}

    def test_finds_nothing_wrong_here(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder, contextlib.redirect_stdout(io.StringIO()) as shown:
            with contextlib.redirect_stderr(io.StringIO()):
                make(folder)
            with mock.patch.dict(os.environ, {"MERTVOX_MODEL": folder, "MERTVOX_DEVICE": "cpu"}), mock.patch.object(doctor, "nvidia_cards", return_value=[]):
                self.assertEqual(doctor.doctor(), 0, shown.getvalue())
        for name in ("System", "Python", "PyTorch", "Device", "VoxCPM", "Memory", "Model", "Sound", "Ready."):
            self.assertIn(name, shown.getvalue())

    def test_nvidia_card_with_the_wrong_pytorch(self):
        for cuda, answer in ((None, "PyTorch without NVIDIA support"), ("12.8", "update the NVIDIA driver")):
            with mock.patch.object(doctor, "nvidia_cards", return_value=["NVIDIA GeForce RTX 4070, 580.88, 12282 MiB"]), \
                    mock.patch.object(torch.cuda, "is_available", return_value=False), mock.patch.object(torch.version, "cuda", cuda), \
                    mock.patch.dict(os.environ, {"MERTVOX_DEVICE": "cpu"}):
                state, text, fix = self.report(doctor.check_torch)["NVIDIA"]
            self.assertEqual(state, "problem")
            self.assertIn(answer, text + fix)
            self.assertIn("torch==2.9.1", fix)

    def test_repair_command_fits_the_environment(self):
        with mock.patch("importlib.util.find_spec", return_value=None):
            self.assertIn("uv pip install --torch-backend=cu126", doctor.torch_command("cu126"))
        with mock.patch("importlib.util.find_spec", return_value=True):
            self.assertIn("https://download.pytorch.org/whl/cu128", doctor.torch_command())

    def test_a_device_that_does_not_work(self):
        with mock.patch.dict(os.environ, {"MERTVOX_DEVICE": "cuda:9"}):
            state, name, text, fix = doctor.check_device(torch)
        self.assertEqual((state, fix), ("problem", "remove the environment variable MERTVOX_DEVICE"))

    def test_model_disk_and_login(self):
        from huggingface_hub.errors import LocalEntryNotFoundError

        with mock.patch("huggingface_hub.snapshot_download", side_effect=LocalEntryNotFoundError("gone")), mock.patch.dict(os.environ), \
                mock.patch("huggingface_hub.get_token", return_value=None), mock.patch.object(doctor, "DOWNLOAD", 10**9):
            os.environ.pop("MERTVOX_MODEL", None)
            report = self.report(doctor.check_model)
        self.assertEqual({name: state for name, (state, _, _) in report.items()}, {"Model": "note", "Disk": "problem", "Login": "note"})
        self.assertIn("mertvox setup", report["Login"][2])


if __name__ == "__main__":
    unittest.main()
