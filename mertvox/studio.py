"""The MertVox studio: a chat-like screen in the terminal. Type a text and it is read aloud; commands start with "/"."""
import atexit
import contextlib
import difflib
import json
import locale
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

from .catalog import LANGUAGES, OWN_VOICES, VOICES, base_language, check_input, decoded, default_voice, voices
from .screen import Running, box, paint, understands_codes

try:
    import readline
except ImportError:  # Windows
    readline = None

HOME = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config") / "mertvox"
MOST_TAKES = 12
COMMANDS = {
    "help": "this list",
    "lang": "language: /lang, then /lang es",
    "voice": "voice: /voice, then /voice 2, /voice joy or /voice my-recording.wav",
    "hear": "hear a voice before you use it: /hear joy",
    "takes": f"readings per text, 1-{MOST_TAKES}: /takes 6",
    "again": "read the last text again, with new takes",
    "play": "play a take: /play 2",
    "stop": "stop the sound",
    "open": "open the folder of the last text",
    "file": "read a text file: /file story.txt",
    "set": "all settings; change one: /set autoplay off",
    "clear": "clear the screen",
    "quit": "leave",
}
SETTINGS = {
    "lang": "language of the text",
    "voice": "default, a name from /voice, or a wav file",
    "takes": "readings per text",
    "autoplay": "on, off: play the first take when it is ready",
    "clean": "auto, on, off: hiss removal (auto: on, except for Turkish)",
    "adapter": "none, or your own LoRA file from training/train_mac.py",
    "out": "folder for the wav files",
}
EXAMPLES = {
    "en": "I still have the tape. Your grandpa's laughing at something, way off camera.",
    "tr": "Yarın sabah erkenden çıkıyoruz, hava da güzel görünüyor.",
    "es": "Todavía tengo guardado el número de mi abuela.",
    "pt": "Eu ainda tenho o número da minha avó salvo no celular.",
    "de": "Morgen früh fahren wir los, und das Wetter sieht gut aus.",
    "fr": "Demain matin, on part tôt, et il va faire beau.",
    "it": "Domani mattina partiamo presto, e il tempo sembra bello.",
    "ru": "Завтра утром мы выезжаем рано, и погода хорошая.",
    "ar": "سنخرج غدًا في الصباح الباكر، والطقس جميل.",
    "ja": "明日の朝は早く出かけます。天気もよさそうです。",
    "zh": "明天早上我们很早出发，天气看起来也不错。",
    "id": "Besok pagi kita berangkat lebih awal, cuacanya juga bagus.",
}


class Mistake(Exception):
    """Something the user can correct; shown as one line."""


def system_language():
    """The language of the computer if it has its own voice here, else English."""
    names = [os.environ.get(name, "") for name in ("LC_ALL", "LC_MESSAGES", "LANG")] + [locale.getlocale()[0] or ""]
    if os.name == "nt":  # getlocale() says "Turkish_Türkiye" there, not "tr_TR"
        import ctypes

        names.append(locale.windows_locale.get(ctypes.windll.kernel32.GetUserDefaultUILanguage(), ""))
    return next((name[:2].lower() for name in names if name[:2].lower() in OWN_VOICES and name[2:3] in ("", "_", "-", ".")), "en")


def checked(name, value):
    """Return the value of a setting in its final form, or raise Mistake."""
    value = str(value).strip()
    word = value.lower()
    if name == "lang":
        by_name = {own.lower(): code for code, own in OWN_VOICES.items()}
        code = by_name.get(word) or base_language(word)
        if code not in LANGUAGES:
            raise Mistake(f"Unknown language '{value}'. Type /lang to see the list.")
        return code
    if name == "takes":
        if not word.isdecimal() or not 1 <= int(word) <= MOST_TAKES:
            raise Mistake(f"Takes must be a number from 1 to {MOST_TAKES}.")
        return int(word)
    if name == "voice":
        if word == "default" or word in voices():
            return word
        return sound_file(value, ".wav", "voice", "Type /voice to see the list.")
    if name == "adapter":
        return "none" if word in ("none", "off") else sound_file(value, ".safetensors", "adapter", "Type 'none' to use none.")
    if name == "out":
        return str(Path(unquote(value)).expanduser().resolve())
    choices = {"autoplay": ("on", "off"), "clean": ("auto", "on", "off")}[name]
    if word not in choices:
        raise Mistake(f"{name} can be {', '.join(choices)}.")
    return word


def unquote(path):
    """A file dragged into the terminal arrives with quotes or backslashes."""
    path = path.strip()
    if len(path) > 1 and path[0] == path[-1] and path[0] in "'\"":
        return path[1:-1]
    return path.replace("\\ ", " ") if os.name != "nt" else path


def sound_file(value, ending, kind, advice):
    path = Path(unquote(value)).expanduser()
    if path.suffix.lower() != ending or not path.is_file():
        near = difflib.get_close_matches(value.lower(), voices(), 1) if kind == "voice" else []
        raise Mistake(f"Unknown {kind} '{value}'. " + (f"Did you mean {near[0]}? " if near else "") + advice)
    return str(path.resolve())


def too_long(lengths):
    """Takes much longer than the shortest one: their end is often broken. `lengths`: name -> seconds"""
    return [name for name, seconds in lengths.items() if seconds > 1.6 * min(lengths.values())]


def player():
    """The command that plays a wav file on this computer, or None."""
    if os.name == "nt":  # Python itself can play there; as its own process it can be stopped like the others
        return [sys.executable, "-I", "-c", "import sys, winsound; winsound.PlaySound(sys.argv[1], winsound.SND_FILENAME)"]
    options = (["afplay"], ["ffplay", "-nodisp", "-autoexit", "-loglevel", "quiet"], ["pw-play"], ["paplay"], ["aplay", "-q"])
    return next((command for command in options if shutil.which(command[0])), None)


def open_folder(path):
    if os.name == "nt":
        os.startfile(path)
        return
    if sys.platform != "darwin" and not (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")):
        return  # a server or SSH: there is no window to open, and xdg-open would start a browser inside the terminal
    command = "open" if sys.platform == "darwin" else "xdg-open"
    if shutil.which(command):
        subprocess.run([command, str(path)], check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def more_lines_wait():
    """Are the other lines of a pasted text already waiting? They belong to the same text."""
    if os.name == "nt":
        import msvcrt

        time.sleep(0.05)
        return msvcrt.kbhit()
    import select

    return bool(select.select([sys.stdin], [], [], 0.05)[0])


def folder_name(text):
    words = "".join(c if c.isalnum() else " " for c in text.lower().replace("\u0307", "")).split()  # the dot that lower() splits from a capital İ
    return f"{time.strftime('%Y%m%d-%H%M%S')}-{'-'.join(words[:5])[:40]}".rstrip("-")


class Studio:
    def __init__(self, home=HOME, engine=None):
        """engine: a function (lang, adapter) that returns the voice engine; tests give a small one."""
        self.home = home
        self.build = engine or self._real_engine
        self.engine = self.loaded = self.sound = self.log = None
        self.text = self.folder = None
        self.lengths = {}  # take number -> seconds, for the last text
        self.settings = {"lang": system_language(), "voice": "default", "takes": 3, "autoplay": "on", "clean": "auto",
                         "adapter": "none", "out": str(Path("output").resolve())}
        self._read_settings()

    # Settings

    def _read_settings(self):
        try:
            saved = json.loads((self.home / "settings.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return
        for name in SETTINGS:
            if isinstance(saved, dict) and name in saved and name != "out":
                with contextlib.suppress(Mistake):  # for example a voice file that was deleted
                    self.settings[name] = checked(name, saved[name])

    def change(self, name, value):
        self.settings[name] = checked(name, value)
        if name == "lang":
            self.settings["voice"] = "default"
        self.home.mkdir(parents=True, exist_ok=True)
        # The output folder belongs to the place where the studio was started, so it is not remembered.
        saved = {key: v for key, v in self.settings.items() if key != "out"}
        (self.home / "settings.json").write_text(json.dumps(saved, ensure_ascii=False, indent=2), encoding="utf-8")
        shown = self.voice if name == "voice" else self.settings[name]
        print(paint(f"  ✓ {name}: {OWN_VOICES.get(shown, shown) if name == 'lang' else shown}", "green"))

    @property
    def voice(self):
        voice = self.settings["voice"]
        return default_voice(self.settings["lang"]) if voice == "default" else voice

    # Lists

    def voice_list(self):
        """Voices for the language of the text first, then the others."""
        lang, every = self.settings["lang"], voices()
        return sorted(every, key=lambda name: (name != default_voice(lang), every[name]["made_for"] != lang))

    def show_voices(self):
        lang, every, lines = self.settings["lang"], voices(), []
        for number, name in enumerate(self.voice_list(), 1):
            mark = "●" if name == self.voice else " "
            lines.append(f"{mark} {number:>2}  {name:<9} {every[name]['made_for']}  {every[name]['about']}")
        if self.voice not in every:
            lines.insert(0, f"●     {self.voice}")
        box(f"Voices · best for {OWN_VOICES.get(lang, lang)} first", lines)
        print("  Choose: /voice 2 or /voice joy   Hear it first: /hear joy   Your own: /voice my-recording.wav")

    def show_languages(self):
        lines = [f"{'●' if code == self.settings['lang'] else ' '} {code}  {name}" for code, name in OWN_VOICES.items()]
        others = [code for code in LANGUAGES if code not in OWN_VOICES]
        box("Languages", [*lines, "", "Not tested here, read with an English voice:", " ".join(others[:9]), " ".join(others[9:])])
        print("  Choose: /lang es")

    def show_settings(self):
        box("Settings", [f"{name:<9} {self.settings[name]!s:<9} {about}" for name, about in SETTINGS.items()], "pink")
        print("  Change: /set takes 6")

    def show_help(self):
        box("Write a text and press Enter", [
            EXAMPLES.get(self.settings["lang"], EXAMPLES["en"]), "",
            "Write the way people speak: short sentences, normal punctuation.",
            "Every take sounds different. Listen and keep the best one.",
            "Ctrl-C stops the reading that is running."])
        box("Commands", [f"/{name:<6} {about}" for name, about in COMMANDS.items()])

    # Reading

    def _quiet(self):
        """Send what the libraries print to a log file. It stays open: they keep writing to it later."""
        if self.log is None:
            self.home.mkdir(parents=True, exist_ok=True)
            self.log = open(self.home / "last.log", "w", encoding="utf-8")
        both = contextlib.ExitStack()
        both.enter_context(contextlib.redirect_stdout(self.log))
        both.enter_context(contextlib.redirect_stderr(self.log))
        return both

    def _real_engine(self, lang, adapter):
        with Running("Starting PyTorch"), self._quiet():
            from .engine import MertVox, model_folder
        model_folder()  # the first time this downloads 5.1 GB and shows its own progress
        with Running("Loading the model"), self._quiet():
            engine = MertVox(lang, adapter=adapter)
        if engine.warning:  # what the engine prints goes to the log file
            print("  " + engine.warning)
        return engine

    def _prepare(self, lang):
        adapter = None if self.settings["adapter"] == "none" else self.settings["adapter"]
        key = (lang, adapter)
        if self.loaded and self.loaded != key:
            from .engine import adapters

            if adapters(*self.loaded) != adapters(*key):
                self.engine = self.loaded = None  # give the memory back before the next one is loaded
        if self.engine is None:
            self.engine = self.build(lang, adapter)
        self.engine.lang, self.loaded = lang, key

    def read(self, text, again=False):
        import soundfile as sf

        lang, voice = self.settings["lang"], self.voice
        check_input(text, lang, voice)
        self._prepare(lang)
        if not again:
            self.text, self.lengths = text, {}
            self.folder = Path(self.settings["out"]) / folder_name(text)
        self.folder.mkdir(parents=True, exist_ok=True)
        (self.folder / "text.txt").write_text(text + "\n", encoding="utf-8")
        first, takes = max(self.lengths, default=0) + 1, self.settings["takes"]
        cleaned = {"auto": None, "on": True, "off": False}[self.settings["clean"]]
        try:
            seeds = range(first, first + takes)
            with Running(f"Reading {takes} takes" if takes > 1 else "Reading one take"), self._quiet():
                waves = self.engine.takes(text, voice, seeds, cleaned=cleaned)
            for seed, wave in zip(seeds, waves):
                if wave is None:
                    print(f"  Take {seed} became too long and was left out. Use a shorter text.")
                    continue
                sf.write(self.take(seed), wave, self.engine.sample_rate)
                self.lengths[seed] = len(wave) / self.engine.sample_rate
            if self.settings["autoplay"] == "on":
                self.play(self.take(next(seed for seed, wave in zip(seeds, waves) if wave is not None)))
        finally:
            if self.lengths:
                self.show_takes()

    def take(self, number):
        return self.folder / f"take-{number}.wav"

    def show_takes(self):
        broken = too_long(self.lengths)
        box("Takes", [f"{number:>2}  {seconds:5.1f} s" + ("  much longer than the others: the end may be broken" if number in broken else "")
                      for number, seconds in self.lengths.items()], "green")
        print(f"  {self.folder}")
        print(paint("  Next: /play 2 · /again for new takes · /open for the folder", "dim"))

    # Sound

    def play(self, path):
        self.stop()
        command = player()
        if command is None:
            print(f"  No program to play sound was found. The file: {path}")
            return
        self.sound = subprocess.Popen([*command, str(path)], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def stop(self):
        if self.sound and self.sound.poll() is None:
            self.sound.terminate()
            self.sound.wait()
        self.sound = None

    # Commands

    def command(self, line):
        name, _, rest = line[1:].strip().partition(" ")
        name, rest = name.lower(), rest.strip()
        if name in ("help", ""):
            self.show_help()
        elif name == "lang":
            self.change("lang", rest) if rest else self.show_languages()
        elif name == "voice":
            self.change("voice", self._voice_name(rest)) if rest else self.show_voices()
        elif name == "hear":
            voice = checked("voice", self._voice_name(rest or self.voice))
            voice = default_voice(self.settings["lang"]) if voice == "default" else voice
            self.play(VOICES / f"{voice}.wav" if voice in voices() else voice)
        elif name == "takes":
            self.change("takes", rest) if rest else print(f"  {self.settings['takes']} takes per text. Change: /takes 6")
        elif name == "again":
            if not self.text:
                raise Mistake("Nothing was read yet. Write a text first.")
            self.read(self.text, again=True)
        elif name == "play":
            if not self.lengths:
                raise Mistake("Nothing was read yet. Write a text first.")
            number = int(rest) if rest.isdecimal() else None if rest else max(self.lengths)
            if number not in self.lengths:
                raise Mistake(f"There is no take '{rest}'. Takes: {', '.join(map(str, self.lengths))}")
            self.play(self.take(number))
        elif name == "stop":
            self.stop()
        elif name == "open":
            folder = self.folder or Path(self.settings["out"])
            if not folder.is_dir():
                raise Mistake("Nothing was read yet. Write a text first.")
            print(f"  {folder}")
            open_folder(folder)
        elif name == "file":
            try:
                text = decoded(Path(unquote(rest)).expanduser().read_bytes())
            except OSError:
                raise Mistake(f"Cannot read the text file '{rest}'.") from None
            self.read(text.strip())
        elif name == "set":
            setting, _, value = rest.partition(" ")
            if setting and setting not in SETTINGS:
                raise Mistake(f"Unknown setting '{setting}'. Settings: {', '.join(SETTINGS)}")
            self.change(setting, self._voice_name(value) if setting == "voice" else value) if value else self.show_settings()
        elif name == "clear":
            print("\033[2J\033[H" if understands_codes(sys.stdout) else "\n" * 50, end="")
        elif name in ("quit", "exit", "q"):
            raise EOFError
        else:
            near = difflib.get_close_matches(name, COMMANDS, 1)
            raise Mistake(f"Unknown command '/{name}'. " + (f"Did you mean /{near[0]}?" if near else "Type /help."))

    def _voice_name(self, value):
        """A number from the /voice list stands for that voice."""
        names = self.voice_list()
        return names[int(value) - 1] if value.isdecimal() and 1 <= int(value) <= len(names) else value

    # The loop

    def handle(self, line):
        """Do what one line asks for. Returns False when the user wants to leave."""
        try:
            if line.startswith("/"):
                self.command(line)
            elif line.lower() in ("quit", "exit"):
                return False
            elif line.lower() in ("help", "?"):
                self.show_help()
            elif line:
                self.read(line)
        except EOFError:
            return False
        except KeyboardInterrupt:
            self.stop()
            print("\n  Stopped.")
        except (Mistake, ValueError) as error:
            print(f"  {error}")
        except SystemExit as error:  # no access or no connection, with the steps to take
            print(f"\n  {error}")
        except Exception as error:
            print(f"  Unexpected error ({type(error).__name__}): {error}\n  Details of the libraries: {self.home / 'last.log'}")
        return True

    def _history(self):
        path = self.home / "history"
        with contextlib.suppress(OSError):
            readline.read_history_file(path)
        atexit.register(self._save_history, path)
        words = [f"/{name}" for name in COMMANDS] + [f"/voice {name}" for name in voices()] + [f"/hear {name}" for name in voices()]
        words += [f"/lang {code}" for code in OWN_VOICES] + [f"/set {name}" for name in SETTINGS]
        readline.set_completer(lambda typed, turn: ([w for w in words if w.startswith(typed)] + [None])[turn])
        readline.set_completer_delims("")
        readline.parse_and_bind("bind ^I rl_complete" if "libedit" in (readline.__doc__ or "") else "tab: complete")

    def _save_history(self, path):
        with contextlib.suppress(OSError):
            self.home.mkdir(parents=True, exist_ok=True)
            readline.write_history_file(path)

    def _ask(self):
        if self.sound and self.sound.poll():  # the player gave up
            print(f"  The sound could not be played on this computer. The file: {self.sound.args[-1]}")
            self.sound = None
        voice = self.voice if self.voice in voices() else Path(self.voice).name
        lang = self.settings["lang"]
        print("\n" + paint(f"  {OWN_VOICES.get(lang, lang)} · voice {voice} · {self.settings['takes']} takes · /help", "dim"))
        lines = [input("› ")]
        while sys.stdin.isatty() and more_lines_wait():
            lines.append(input())
        return "\n".join(lines).strip()

    def run(self):
        box("✳ MERTVOX STUDIO", [
            "Write a text, and it is read aloud. On this computer, free.", "",
            "Try:   " + EXAMPLES.get(self.settings["lang"], EXAMPLES["en"]),
            "Help:  /help    Voices: /voice    Languages: /lang    Leave: /quit"], "pink")
        if readline and sys.stdin.isatty():
            self._history()
        while True:
            try:
                if not self.handle(self._ask()):
                    break
            except EOFError:
                break
            except KeyboardInterrupt:
                self.stop()
                print("\n  Type /quit to leave.")
            except UnicodeDecodeError:
                print("  The text could not be read. Please type it again.")
        self.stop()
