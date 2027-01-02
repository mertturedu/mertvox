import argparse
import contextlib
import sys
import time
from pathlib import Path

from . import __version__
from .screen import clock, ready, understands_codes

# The text of tests/reference_tr.wav. It is Turkish, because the settings were tuned in Turkish.
CHECK_TEXT = ("Babaannemin telefon numarasını hâlâ saklıyorum. Bir anlamı olmadığı için aramıyorum. Geçen gün elim yanlışlıkla "
              "değdi ve telefon bir kez çaldı. Hemen kapattım, ardından kapattığıma pişman oldum.")


def main():
    ready()
    try:
        run()
    except KeyboardInterrupt:
        print("\nStopped.", file=sys.stderr)
        sys.exit(130)
    except ValueError as error:
        if "KV cache is full" not in str(error):
            raise
        sys.exit(str(error))


def run():
    parser = argparse.ArgumentParser(prog="mertvox", description="Storytelling text to speech in 12 languages. Without a command it opens the studio.")
    parser.add_argument("--version", action="version", version=f"MertVox {__version__}")
    commands = parser.add_subparsers(dest="command")
    commands.add_parser("studio", help="write texts, choose voices and listen, in the terminal (default)")
    say = commands.add_parser("say", help="read a text aloud into wav files")
    say.add_argument("text", help='the text, or "-" to read it from standard input')
    say.add_argument("--lang", default="en", help="en, tr, es, pt, de, fr, it, ru, ar, ja, zh, id have their own voice; VoxCPM2 knows 30 languages. Default: en")
    say.add_argument("--voice", help="a name from 'mertvox voices', or the path of a wav file you may use. Default: the voice of the language")
    say.add_argument("--device", help="cuda, mps or cpu. Default: the fastest one that has enough memory")
    say.add_argument("--adapter", help="your own LoRA file from training/train_mac.py")
    say.add_argument("--takes", type=int, default=3, help="how many readings to make; choose the best by ear. Default: 3")
    say.add_argument("--seed", type=int, default=1, help="seed of the first reading. Default: 1")
    say.add_argument("--out", default="output", help="folder for the wav files. Default: output")
    say.add_argument("--no-clean", action="store_true", help="keep the raw sound of the model (the cleaner is off for Turkish anyway)")
    commands.add_parser("voices", help="list the built-in voices")
    commands.add_parser("setup", help="get the voice model: log in to Hugging Face, accept the conditions, download 5.2 GB, once")
    commands.add_parser("doctor", help="look for problems: PyTorch, graphics card, memory, model, login. Downloads nothing")
    check = commands.add_parser("check", help="make the reference reading and compare it: is the installation right?")
    check.add_argument("--out", default="output")
    check.add_argument("--exact", action="store_true", help="for developers: use the full Turkish model in the folder MERTVOX_FULL; identical on the author's Mac")
    args = parser.parse_args()

    from .catalog import check_input, decoded, voices

    if args.command in (None, "studio"):
        from .studio import Studio

        Studio().run()
        return
    if args.command == "voices":
        for name, info in voices().items():
            print(f"{name:10} {info['about']}\n{'':10} {info['source']}")
        return
    if args.command == "setup":
        from .first import first_start

        if not first_start(ask=False):
            sys.exit(1)
        print("The voice model is on this computer. Type: mertvox")
        return
    if args.command == "doctor":
        from .doctor import doctor

        sys.exit(1 if doctor() else 0)
    if args.command == "say":
        try:
            text = decoded(sys.stdin.buffer.read()) if args.text == "-" else args.text
            check_input(text, args.lang, args.voice)
        except ValueError as error:
            parser.error(str(error))
    import soundfile as sf

    from .progress import Reading, start_engine
    from .studio import HOME, silence, too_long

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    # The progress goes to stderr, so the output stays a clean list of files. In a terminal the libraries write to a log file instead.
    quiet = silence(HOME / "last.log") if understands_codes(sys.stderr) else contextlib.nullcontext
    started = time.time()
    if args.command == "check":
        import numpy as np

        if args.exact:
            from .engine import MertVox

            engine = MertVox("tr", exact=True)
        else:
            engine = start_engine("tr", quiet=quiet, stream=sys.stderr)
        with Reading(CHECK_TEXT, "tr", [1], stream=sys.stderr) as reading, quiet():
            wave = engine.takes(CHECK_TEXT, "narrator", [1], progress=reading)[0]
        sf.write(out / "check.wav", wave, engine.sample_rate)
        seconds = len(wave) / engine.sample_rate
        reference = Path(__file__).parents[1] / "tests/reference_tr.wav"
        if reference.exists():
            expected, _ = sf.read(reference, dtype="float32")
            n = min(len(wave), len(expected))
            if abs(len(wave) - len(expected)) < 2400 and np.corrcoef(wave[:n], expected[:n])[0, 1] > 0.99:
                print(f"OK identical to the reference ({seconds:.1f} s, took {time.time() - started:.0f} s)")
                return
        else:
            print(f"reference file not found ({reference}), so the reading was not compared; run this from a clone of the repository")
        good = 10 < seconds < 26
        print(f"{'OK' if good else 'FAILED'} {seconds:.1f} s of speech, not identical to the reference. "
              f"{'This is normal without --exact, and on another GPU or PyTorch version.' if good else 'Expected 10-26 s.'} Listen to {out / 'check.wav'}")
        sys.exit(0 if good else 1)
    engine = start_engine(args.lang, args.adapter, args.device, quiet, sys.stderr, args.voice)
    from .engine import TOGETHER

    lengths, work = {}, 0.0
    seeds = range(args.seed, args.seed + args.takes)
    for i in range(0, len(seeds), TOGETHER):  # finished groups are saved before the next one starts
        group = seeds[i:i + TOGETHER]
        with Reading(text, args.lang, group, stream=sys.stderr) as reading, quiet():
            waves = engine.takes(text, args.voice, group, cleaned=False if args.no_clean else None, progress=reading)
        work += reading.took
        for seed, wave in zip(group, waves):
            if wave is None:
                print(f"SKIPPED seed {seed}: this reading became too long. Use a shorter text", file=sys.stderr)
                continue
            path = out / f"{args.lang}-{Path(args.voice).stem if args.voice else 'default'}-{seed}.wav"
            sf.write(path, wave, engine.sample_rate)
            lengths[path] = len(wave) / engine.sample_rate
            print(path, flush=True)
    print(f"{len(lengths)} take{'s' * (len(lengths) != 1)}, {sum(lengths.values()):.0f} s of speech in {clock(work)}", file=sys.stderr)
    for path in too_long(lengths):
        print(f"CHECK {path}: much longer than the shortest take ({lengths[path]:.0f} s), the end may be broken")


if __name__ == "__main__":
    main()
