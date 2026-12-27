# Guide for AI assistants

Follow the steps in order. After each command compare the output with "Expect". Stop and use the error table if it differs.

## 1. Check the computer

```bash
uname -sm; python3 --version; df -h .
```

Expect: macOS `arm64`, or Linux with an NVIDIA GPU (not tested yet: tell the user). Python 3.10-3.12. At least 12 GB free. If Python is another version, run `uv venv --python 3.12 .venv` in step 2 instead of `python3.12 -m venv .venv`.

## 2. Install

```bash
git clone https://github.com/mertturedu/mertvox && cd mertvox
python3.12 -m venv .venv && source .venv/bin/activate
pip install -e .        # with a uv environment: uv pip install -e .
mertvox voices
```

Expect: 15 voices: `narrator`, `chat`, `joy`, `donor` and one for each of `en es pt de fr it ru ar ja zh id`.

## 3. Get access and check the engine

The user must do this part once: open https://huggingface.co/mertturedu/mertvox , log in, accept the access request, then run `hf auth login`. Never ask the user to paste a token into the chat.

```bash
mertvox check
```

Expect: a line that starts with `OK`. The first run downloads 5.1 GB and continues if it is interrupted. "not identical to the reference" is normal here. On an Apple Silicon Mac `mertvox check --exact` can print `OK identical to the reference`; it downloads another 4.6 GB and is only needed when you change `engine.py`.

## 4. Speak

```bash
mertvox say "TEXT" --lang tr --voice narrator --takes 3 --out output
```

`--lang` can be `tr en es pt de fr it ru ar ja zh id`; leave `--voice` out to use the voice of that language. Expect: one path per take. You cannot hear the files: ask the user to listen and choose. Never claim that a reading sounds good.

## Errors

| Message | What to do |
|---|---|
| `requires a different Python` | use Python 3.10-3.12 |
| `module 'torch.jit' has no attribute 'script'` | PyTorch is too new for VoxCPM; run `pip install -e .` again, it pins 2.9.1 |
| `MPS backend out of memory`, `CUDA out of memory` | close other programs that use the GPU; run one engine at a time |
| `ACCESS NEEDED` | the user accepts the request on the model page and runs `hf auth login`; a token must allow reading gated repositories |
| download stops | run the same command again; it continues |
| `the text has N characters` | split at a paragraph and read each part |
| `unknown voice` | use a name from `mertvox voices` or the path of a wav file |
| noisy or broken speech on a Mac | unset `VOXCPM_MPS_DTYPE`; speech needs float32 there |

Without internet: put the files of the Hugging Face repository in a folder and set `MERTVOX_MODEL=/that/folder`.

## Do not change without a listening test

`TURKISH_SHARE`, `GUIDANCE`, `STEPS`, `TEMPERATURE`, `CACHE` and the solver in `mertvox/engine.py`. Any of them changes every reading. Read `LESSONS.md` first, change one thing, and let a person compare blind.

## Rules

- Keep `NOTICE` and `LICENSE`; the licences require it.
- Use only voices with permission. Do not imitate real people.
- Do not commit models, private recordings or access tokens.

## Files

`mertvox/engine.py` engine · `mertvox/cli.py` commands · `mertvox/voices/` voices and sources · `training/train_mac.py` training · `tests/reference_tr.wav` reference reading · `docs/` web page · `demo.ipynb` Colab
