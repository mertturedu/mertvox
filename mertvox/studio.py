"""The MertVox studio: a chat-like screen in the terminal. Type a text and it is read aloud; commands start with "/"."""
import contextlib
import difflib
import json
import locale
import os
import platform
import shutil
import subprocess
import sys
import time
from pathlib import Path

from .catalog import LANGUAGES, OWN_VOICES, VOICES, base_language, check_input, decoded, default_voice, voices
from .progress import Reading, start_engine
from .screen import LEVELS, LOGO, box, clock, code, columns, cut, first_screen, paint, short_path, sound_wave, understands_codes, wrap

HOME = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config") / "mertvox"
MOST_TAKES = 12
COMMANDS = {
    "help": "all commands, with examples",
    "lang": "choose the language: /lang, or /lang es",
    "voice": "choose the voice: /voice, or /voice joy, /voice my-recording.wav",
    "hear": "hear a voice before you use it: /hear joy",
    "takes": f"readings per text, 1-{MOST_TAKES}: /takes 6",
    "again": "read the last text again, with new takes",
    "play": "play a take: /play 2",
    "stop": "stop the sound",
    "open": "open the folder of the last text",
    "file": "read a text file: /file story.txt",
    "set": "see and change the settings: /set, or /set autoplay off",
    "setup": "get the voice model: login, conditions, download (once)",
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
CHOICES = {"autoplay": ["on", "off"], "clean": ["auto", "on", "off"]}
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
    if word not in CHOICES[name]:
        raise Mistake(f"{name} can be {', '.join(CHOICES[name])}.")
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


def computer():
    """The chip, its memory, and the graphics card if there is one. Quick: without PyTorch."""
    from .doctor import nvidia_cards

    name = ""
    with contextlib.suppress(OSError, subprocess.SubprocessError):
        if sys.platform == "darwin":
            name = subprocess.run(["sysctl", "-n", "machdep.cpu.brand_string"], capture_output=True, text=True, timeout=3).stdout.strip()
        else:
            cards = nvidia_cards()
            name = cards[0].split(",")[0].replace("NVIDIA ", "").replace("GeForce ", "") if cards else ""
    name = name or platform.processor() or platform.machine()
    with contextlib.suppress(ImportError):
        import psutil

        name = f"{cut(name, 28)} · {psutil.virtual_memory().total / 2**30:.0f} GB"
    return name


def ago(seconds):
    for size, name in ((86400, "day"), (3600, "hour"), (60, "min")):
        if seconds >= size:
            count = int(seconds // size)
            return f"{count} {name}{'s' if count > 1 and name != 'min' else ''} ago"
    return "just now"


def logo(rows=3):
    """A sound wave in the colours of MertVox, as lines."""
    heights = (3, 7, 12, 18, 11, 6, 15, 24, 17, 9, 5, 13, 21, 14, 8, 4, 10, 6, 2)
    colors = [LOGO[i * len(LOGO) // len(heights)] for i in range(len(heights))]
    return [" ".join(code(LEVELS[min(8, max(0, height - 8 * row))], f"38;5;{color}") for height, color in zip(heights, colors)) for row in reversed(range(rows))]


def folder_name(text):
    words = "".join(c if c.isalnum() else " " for c in text.lower().replace("\u0307", "")).split()  # the dot that lower() splits from a capital İ
    return f"{time.strftime('%Y%m%d-%H%M%S')}-{'-'.join(words[:5])[:40]}".rstrip("-")


def silence(path):
    """Returns a context in which everything the libraries print goes to a log file. The file stays open: they keep writing to it later."""
    path.parent.mkdir(parents=True, exist_ok=True)
    log = open(path, "w", encoding="utf-8")

    @contextlib.contextmanager
    def quiet():
        with contextlib.redirect_stdout(log), contextlib.redirect_stderr(log):
            yield

    quiet.close = log.close
    return quiet


class Studio:
    def __init__(self, home=HOME, engine=None):
        """engine: a function (lang, adapter, voice) that returns the voice engine; tests give a small one."""
        self.home = home
        self.build = engine or self._real_engine
        self.engine = self.loaded = self.sound = self.log = self.line = None
        self.playing = None  # name, start and length of the sound that is played
        self.text = self.folder = None
        self.lengths, self.waves = {}, {}  # take number -> seconds and sound, for the last text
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

    def choose_voice(self):
        from .ask import pick

        lang, names, every = self.settings["lang"], self.voice_list(), voices()
        rows = [f"{name:<9} {every[name]['made_for']}  {every[name]['about']}" for name in names]
        at = names.index(self.voice) if self.voice in names else 0
        found = pick(f"Voice · best for {OWN_VOICES.get(lang, lang)} first", rows, at, lambda number: self.play(VOICES / f"{names[number]}.wav", names[number]),
                     "Your own recording: /voice my-recording.wav")
        self.stop()
        if found is not None:
            self.change("voice", names[found])

    def choose_language(self):
        from .ask import pick

        codes = list(OWN_VOICES)
        at = codes.index(self.settings["lang"]) if self.settings["lang"] in codes else 0
        others = [name for name in LANGUAGES if name not in OWN_VOICES]
        found = pick("Language of your texts", [f"{name}  {OWN_VOICES[name]}" for name in codes], at,
                     note=f"{len(others)} more, not tested here: /lang {others[0]}, /lang {others[1]} … (see /help)")
        if found is not None:
            self.change("lang", codes[found])

    def choose_setting(self):
        from .ask import pick

        names = list(SETTINGS)
        found = pick("Settings", [f"{name:<9} {short_path(self.settings[name]):<14} {SETTINGS[name]}" for name in names])
        if found is None:
            return
        name = names[found]
        values = {"takes": [str(number) for number in range(1, MOST_TAKES + 1)], **CHOICES}.get(name)
        if name == "lang":
            self.choose_language()
        elif name == "voice":
            self.choose_voice()
        elif values:
            value = pick(f"{name}: {SETTINGS[name]}", values, values.index(str(self.settings[name])))
            if value is not None:
                self.change(name, values[value])
        else:
            print(f"  Type it: /set {name} " + ("none, or the path of a file" if name == "adapter" else "the path of a folder"))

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
        box("Settings", [f"{name:<9} {short_path(self.settings[name]):<9} {about}" for name, about in SETTINGS.items()], "pink")
        print("  Change: /set takes 6")

    def show_help(self):
        box("Write a text and press Enter", [
            EXAMPLES.get(self.settings["lang"], EXAMPLES["en"]), "",
            "Write the way people speak: short sentences, normal punctuation.",
            "Every take sounds different. Listen and keep the best one.",
            "A new line: alt-enter. An earlier text: ↑. Ctrl-c stops a reading."])
        box("Commands", [f"/{name:<6} {about}" for name, about in COMMANDS.items()])

    # Reading

    def _quiet(self):
        if self.log is None:
            self.log = silence(self.home / "last.log")
        return self.log()

    def _real_engine(self, lang, adapter, voice):
        engine = start_engine(lang, adapter, quiet=self._quiet, voice=voice)
        if engine.warning:  # what the engine prints goes to the log file
            print("  " + engine.warning)
        return engine

    def _prepare(self, lang, voice):
        adapter = None if self.settings["adapter"] == "none" else self.settings["adapter"]
        key = (lang, adapter, voice)
        if self.loaded and self.loaded != key:
            from .engine import adapters

            if adapters(*self.loaded) != adapters(*key):
                self.engine = self.loaded = None  # give the memory back before the next one is loaded
        if self.engine is None:
            self.engine = self.build(lang, adapter, voice)
        self.engine.lang, self.loaded = lang, key

    def read(self, text, again=False):
        import soundfile as sf

        lang, voice = self.settings["lang"], self.voice
        check_input(text, lang, voice)
        self._prepare(lang, voice)
        if not again:
            self.text, self.lengths, self.waves = text, {}, {}
            self.folder = Path(self.settings["out"]) / folder_name(text)
        self.folder.mkdir(parents=True, exist_ok=True)
        (self.folder / "text.txt").write_text(text + "\n", encoding="utf-8")
        first, takes = max(self.lengths, default=0) + 1, self.settings["takes"]
        cleaned = {"auto": None, "on": True, "off": False}[self.settings["clean"]]
        seeds, waves = range(first, first + takes), []
        reading = Reading(text, lang, seeds)
        try:
            with reading, self._quiet():
                waves = self.engine.takes(text, voice, seeds, cleaned=cleaned, progress=reading)
            for seed, wave in zip(seeds, waves):
                if wave is None:
                    print(f"  Take {seed} became too long and was left out. Use a shorter text.")
                    continue
                sf.write(self.take(seed), wave, self.engine.sample_rate)
                self.lengths[seed] = len(wave) / self.engine.sample_rate
                self.waves[seed] = wave[::16]  # enough to draw it
        finally:
            if self.lengths:
                spoken = sum(self.lengths.get(seed, 0) for seed in seeds)
                self.show_takes(f"made in {clock(max(1, reading.took))}" + (f", {spoken / reading.took:.1f}× faster than listening" if spoken > reading.took > 0 else ""))
        if self.settings["autoplay"] == "on":
            first = next(seed for seed, wave in zip(seeds, waves) if wave is not None)
            self.play(self.take(first), f"take {first}")

    def take(self, number):
        return self.folder / f"take-{number}.wav"

    def show_takes(self, about=""):
        broken, longest = too_long(self.lengths), max(self.lengths.values())
        lang, room = self.settings["lang"], min(56, columns() - 48)
        print(f"{paint('●', 'green')} {paint('Ready', 'bold')}  " + paint(f"{OWN_VOICES.get(lang, lang)} · {self.voice_name}" + f" · {about}" * bool(about), "dim"))
        for number, seconds in self.lengths.items():
            drawn = sound_wave(self.waves[number], max(4, int(room * seconds / longest)))
            print(f"  {paint(f'{number:>2}', 'bold')}  {paint(drawn, 'violet')}  {seconds:.1f} s"
                  + paint("  very long: the end may be broken", "yellow") * (number in broken))
        print(paint(f"  {short_path(self.folder)}", "dim"))
        print(paint("  /play 2 another take · /again new takes · /open the folder", "dim"))

    @property
    def voice_name(self):
        return self.voice if self.voice in voices() else Path(self.voice).name

    # Sound

    def play(self, path, name=""):
        self.stop()
        command = player()
        if command is None:
            print(f"  No program to play sound was found. The file: {path}")
            return
        self.sound = subprocess.Popen([*command, str(path)], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        with contextlib.suppress(Exception):  # only for the clock in the status line
            import soundfile as sf

            self.playing = name or Path(path).stem, time.monotonic(), sf.info(str(path)).duration

    def stop(self):
        if self.sound and self.sound.poll() is None:
            self.sound.terminate()
            self.sound.wait()
        self.sound = self.playing = None

    # Commands

    def command(self, line):
        name, _, rest = line[1:].strip().partition(" ")
        name, rest = name.lower(), rest.strip()
        if name in ("help", ""):
            self.show_help()
        elif name == "lang":
            self.change("lang", rest) if rest else self.choose_language() if self.line else self.show_languages()
        elif name == "voice":
            self.change("voice", self._voice_name(rest)) if rest else self.choose_voice() if self.line else self.show_voices()
        elif name == "hear":
            voice = checked("voice", self._voice_name(rest or self.voice))
            voice = default_voice(self.settings["lang"]) if voice == "default" else voice
            self.play(VOICES / f"{voice}.wav" if voice in voices() else voice, Path(voice).stem)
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
            self.play(self.take(number), f"take {number}")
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
            if value:
                self.change(setting, self._voice_name(value) if setting == "voice" else value)
            else:
                self.choose_setting() if self.line and not setting else self.show_settings()
        elif name == "setup":
            from .first import first_start

            if first_start(ask=False):
                print("  The voice model is on this computer.")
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

    def options(self, typed):
        """The menu for what is typed so far: (text to put in, name, explanation)."""
        name, space, rest = typed[1:].partition(" ")
        rest, every = rest.lower(), voices()
        if not space:
            begin = [word for word in COMMANDS if word.startswith(name.lower())]
            return [(f"/{word}" + " " * (word == "file"), f"/{word}", COMMANDS[word]) for word in begin]
        if name in ("voice", "hear"):
            rows = [(word, every[word]["about"]) for word in self.voice_list()]
        elif name == "lang":
            rows = list(OWN_VOICES.items())
        elif name == "play":
            rows = [(str(number), f"{seconds:.1f} s") for number, seconds in self.lengths.items()]
        elif name == "set" and " " in rest:
            name, _, rest = f"set {rest}".rpartition(" ")
            rows = [(value, "") for value in CHOICES.get(name[4:], [])]
        elif name == "set":
            rows = [(word + " ", about) for word, about in SETTINGS.items()]
        else:
            rows = []
        return [(f"/{name} {word}", word.strip(), about) for word, about in rows if word.startswith(rest)]

    def status(self):
        lang = self.settings["lang"]
        text = f"{OWN_VOICES.get(lang, lang)} · {self.voice_name} · {self.settings['takes']} take{'s' * (self.settings['takes'] > 1)}"
        if self.playing and self.sound and self.sound.poll() is None:
            name, start, length = self.playing
            now = min(time.monotonic() - start, length)
            part = int(10 * now / max(length, 0.1))
            text = f"▶ {name}  {'━' * part}{'─' * (10 - part)}  {int(now) // 60}:{int(now) % 60:02d} / {int(length) // 60}:{int(length) % 60:02d}  ·  {text}"
        return text

    def _ask(self):
        if self.sound and self.sound.poll():  # the player gave up
            print(f"  The sound could not be played on this computer. The file: {self.sound.args[-1]}")
            self.sound = None
        print()
        if not self.line:
            print(f"  {self.status()} · /help")
            return input("› ").strip()
        text = self.line.ask().strip()
        if text:
            print(paint("› ", "violet", "bold") + "\n  ".join(paint(line, "bold") for line in wrap(text, columns() - 2)))
        return text

    def _welcome(self):
        lang = self.settings["lang"]
        left = [paint("Hello!", "bold"), "", *logo(), "", computer(), f"{OWN_VOICES.get(lang, lang)} · voice {self.voice_name}", paint(short_path(self.settings["out"], 34), "dim")]
        help_lines = ["Write a text and press Enter: it is read aloud", f"{'/voice':<8} choose a voice, space plays it", f"{'/lang':<8} 12 languages",
                      f"{'/play 2':<8} hear another take", f"{'/help':<8} everything else"]
        recent = []
        with contextlib.suppress(OSError):
            files = sorted(Path(self.settings["out"]).glob("2*/text.txt"), key=lambda file: file.parent.name, reverse=True)[:3]
            recent = [f"{paint(f'{ago(time.time() - file.stat().st_mtime):<12}', 'dim')} {' '.join(file.read_text(encoding='utf-8').split())}" for file in files]
        from . import __version__

        first_screen(f"MertVox Studio {__version__}", left, [("First steps", help_lines), ("Last texts", recent or [paint("Nothing yet", "dim")])])

    def run(self):
        self._welcome()
        if understands_codes(sys.stdout) and sys.stdin.isatty():
            from .ask import Line
            from .first import first_start

            self.line = Line(self.home / "history.txt", self.options, self.status, lambda: f'Try "{EXAMPLES.get(self.settings["lang"], EXAMPLES["en"])}"')
            first_start()
        while True:
            try:
                if not self.handle(self._ask()):
                    break
            except EOFError:
                break
            except KeyboardInterrupt:
                self.stop()
                if not self.line:
                    print("\n  Type /quit to leave.")
            except UnicodeDecodeError:
                print("  The text could not be read. Please type it again.")
        self.stop()
