# Guide for AI assistants

Follow the steps in order. After each command compare the output with "Expect". Stop and use the error table if it differs.

## 1. Check the computer

```bash
uname -sm; uv --version; df -h .
```

Expect: macOS `arm64`, or Linux or Windows on x86-64 (not tested yet: tell the user). An Intel Mac and Windows on ARM are not possible. At least 15 GB of free disk, and about 7 GB of free memory while speaking (12 without a graphics card). If `uv` is missing, step 2 installs it.

## 2. Install

macOS and Linux:

```bash
curl -fsSL https://raw.githubusercontent.com/mertturedu/mertvox/main/install.sh | sh
```

Windows (PowerShell): `irm https://raw.githubusercontent.com/mertturedu/mertvox/main/install.ps1 | iex`

It gets uv if it is missing and runs `uv tool install` with the PyTorch for the graphics card, without the packages that MertVox does not use. It ends with `mertvox doctor`. The command `mertvox` works in every new shell; in the shell of the installation call it by its full path: `"$(uv tool dir --bin)/mertvox"`.

To change the code, clone the repository instead and run `uv venv --python 3.12 && uv pip install -e .` in the folder; then the command is `.venv/bin/mertvox` (Windows: `.venv\Scripts\mertvox`). With pip, follow the table in `README.md` first, or Windows gets a PyTorch without NVIDIA support.

`mertvox doctor` downloads nothing. Solve every line with `✗` by the command after the arrow. Lines with `!` are only notes; the model and the login come in the next step.

Expect: 34 voices: `narrator`, `chat`, `joy`, the male voices `varen`, `orvan` and `savrin`, `donor`, the English voices `zelya`, `nerisa`, `velmira` (women), `corvan` and `kaelor` (men), and two for each of `en es pt de fr it ru ar ja zh id`: the default (`en`) and the sad one (`en-sad`).

## 3. Get access and check the engine

The user must do this part once, in their own terminal: `mertvox setup`. It opens the login of Hugging Face, shows the page with the access conditions (https://huggingface.co/mertturedu/mertvox) and downloads the model. Never ask the user to paste a token into the chat.

```bash
mertvox check
```

Expect: a line that starts with `OK`. The first run downloads 5.2 GB and continues if it is interrupted; run it in the background. "not identical to the reference" is normal here. On an Apple Silicon Mac `mertvox check --exact` can print `OK identical to the reference`; it needs the full Turkish model (source: `NOTICE`) in the folder `MERTVOX_FULL` and is only for people who change `engine.py`.

## 4. Speak

```bash
mertvox say "TEXT" --lang en --takes 3 --out output
```

`--lang` can be `tr en es pt de fr it ru ar ja zh id`; always set it, because without it the text is read as English. Leave `--voice` out to use the voice of that language, or use `LANGUAGE-sad` for a sad story. English has five more voices: `--voice nerisa` is calm, `zelya` quick, `corvan` deep. A text can have 600 characters, or 300 in Arabic, Japanese and Chinese. Files are named `LANG-VOICE-SEED.wav`, so a new text replaces old takes: use a new `--out` for each text. Expect: one path per take. A line that starts with `CHECK` names a take that is much longer than the others: it is probably broken, make another one with a new `--seed`. You cannot hear the files: ask the user to listen and choose. Never claim that a reading sounds good.

`mertvox` without a command opens an interactive studio for people. Use `mertvox say` yourself, and show the user the studio and the guide in their language (`guides/CODE.md`).

## Errors

| Message | What to do |
|---|---|
| anything unclear | run `mertvox doctor` and follow the arrows |
| `requires a different Python` | use Python 3.10-3.13 |
| `module 'numpy' has no attribute 'row_stack'` | an old installation made by uv; run the installation line again |
| `No matching distribution found for torch==2.9.1`, `no wheels with a matching platform tag` | there is no PyTorch 2.9.1 for an Intel Mac, Windows on ARM or a 32-bit Python |
| `c10.dll`, `WinError 126` | install https://aka.ms/vs/17/release/vc_redist.x64.exe |
| `no kernel image is available` | the card is too old for this PyTorch: `mertvox doctor` shows the command for `cu126` |
| `the paging file is too small`, `WinError 1455` | Windows ran out of memory while loading: close large programs, or let Windows manage the size of the page file |
| `module 'torch.jit' has no attribute 'script'` | PyTorch is too new for VoxCPM; run `pip install -e .` again, it pins 2.9.1 |
| `MPS backend out of memory`, `CUDA out of memory` | close other programs that use the GPU; run one engine at a time; or set `MERTVOX_DEVICE=cpu` |
| `ACCESS NEEDED` | the user accepts the conditions on the model page and runs `mertvox setup`; a token must allow reading gated repositories |
| `NO CONNECTION`, or the download stops | check the internet and run the same command again; it continues |
| `is not a complete model folder` | `MERTVOX_MODEL` points to the wrong folder; it needs `base/` and `mertvox-turkish.safetensors` |
| `the text has N characters`, `KV cache is full` | split at a paragraph and read each part |
| `unknown language` | use a code from the list in the message |
| `the text is not in UTF-8` | save the text file as UTF-8 |
| `unknown voice` | use a name from `mertvox voices` or the path of a wav file |
| a warning about memory or a slow processor | the engine chose what fits; tell the user, `--device cpu` or `MERTVOX_DEVICE=cpu` forces the processor; a card with too little free memory is never forced |

Without internet: put the files of the Hugging Face repository in a folder and set `MERTVOX_MODEL=/that/folder`.

## Do not change without a listening test

`TURKISH_SHARE`, `GUIDANCE` (and `"guidance"` in `voices.json`), `STEPS`, `TEMPERATURE`, `CACHE` in `mertvox/engine.py` and the solver in `mertvox/fast.py`. Any of them changes every reading. Read `LESSONS.md` first, change one thing, and let a person compare blind.

## Rules

- Keep `NOTICE` and `LICENSE`; the licences require it.
- Use only voices with permission. Do not imitate real people.
- Do not commit models, private recordings or access tokens.

## Files

`mertvox/engine.py` settings and voices · `mertvox/fast.py` the network, written for speed · `mertvox/cpu.py` what runs on the card and what on the processor · `mertvox/clean.py` hiss and hum removal (on, except for Turkish; `--no-clean` turns it off) · `mertvox/cli.py` commands · `mertvox/doctor.py` the doctor · `mertvox/voices/` voices and sources · `training/train_mac.py` training · `tests/reference_tr.wav` reference reading · `tests/small_model.py` a tiny random model, so that the tests need no download · `docs/` web page · `demo.ipynb` Colab
