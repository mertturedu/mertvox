# MertVox

Text to speech that reads short stories the way a person tells them. **12 languages**, by **Mert Türedü**.

[Listen to the samples](https://mertturedu.github.io/mertvox/) · [Model on Hugging Face](https://huggingface.co/mertturedu/mertvox) · [Try it in Google Colab](https://colab.research.google.com/github/mertturedu/mertvox/blob/main/demo.ipynb)

**Guide in your language:** [English](guides/en.md) · [Türkçe](guides/tr.md) · [Español](guides/es.md) · [Português](guides/pt.md) · [Deutsch](guides/de.md) · [Français](guides/fr.md) · [Italiano](guides/it.md) · [Русский](guides/ru.md) · [العربية](guides/ar.md) · [日本語](guides/ja.md) · [中文](guides/zh.md) · [Bahasa Indonesia](guides/id.md)

## Install

**macOS, Linux:** open the terminal, copy this line, press Enter.

```bash
curl -fsSL https://raw.githubusercontent.com/mertturedu/mertvox/main/install.sh | sh
```

**Windows:** the same in PowerShell.

```powershell
irm https://raw.githubusercontent.com/mertturedu/mertvox/main/install.ps1 | iex
```

Then open a **new** terminal window and type:

```bash
mertvox
```

The first start leads you through the rest, once: log in to Hugging Face (free), accept the conditions of the [model](https://huggingface.co/mertturedu/mertvox), download it (5.2 GB).

![The start of MertVox in the terminal](docs/studio-start.png)

What the line does: it gets [uv](https://docs.astral.sh/uv/) if you do not have it, and installs the command `mertvox` with its own Python and the PyTorch for your graphics card. No administrator rights, nothing outside your user folder. Read it first if you like: [install.sh](install.sh), [install.ps1](install.ps1). Update: run it again. Remove: `uv tool uninstall mertvox`.

**Something does not work?** `mertvox doctor` looks at PyTorch, the graphics card, memory, the model and the login, and says how to solve each problem. To use the processor instead of the graphics card, set the environment variable `MERTVOX_DEVICE=cpu`.

| Computer | Status |
|---|---|
| Apple Silicon Mac | tested, with 24 GB of memory |
| Linux or Windows (x86-64) with an NVIDIA card. 6 GB or more: everything on the card; 4 GB: shared with the processor | should work, **not tested yet** |
| Linux with an AMD card that ROCm supports | should work, **not tested yet** |
| Linux (12 GB of memory) or Windows (16 GB) without such a card | should work, but slowly; **not tested yet** |
| Intel Mac, Windows on ARM | not possible: there is no PyTorch 2.9.1 for them |

On Windows, Linux and macOS every new version is installed automatically and tested with a tiny model ([results](https://github.com/mertturedu/mertvox/actions)). "Not tested yet" means that nobody has made a real reading on such a computer. You need about 10 GB on the disk.

### Other ways to install

<details><summary>As a folder that you can change (git and uv)</summary>

```bash
git clone https://github.com/mertturedu/mertvox
cd mertvox
uv venv --python 3.12
uv pip install -e .
source .venv/bin/activate
mertvox setup
```

On Windows replace the `source` line by these two: `Set-ExecutionPolicy -Scope Process RemoteSigned` and `.venv\Scripts\activate`. `mertvox` works only while `.venv` is active: repeat the `activate` line in every new terminal.

</details>

<details><summary>With pip instead of uv</summary>

Create and activate an environment with Python 3.10-3.13. Then install the PyTorch for your computer **first** ([official list](https://pytorch.org/get-started/previous-versions/)):

| Computer | First command |
|---|---|
| Mac; Linux with an NVIDIA card | none |
| Windows with an NVIDIA card | `pip install torch==2.9.1 torchaudio==2.9.1 --index-url https://download.pytorch.org/whl/cu128` (GTX 10 and older: `cu126`) |
| Linux with an AMD card | `pip install torch==2.9.1 torchaudio==2.9.1 --index-url https://download.pytorch.org/whl/rocm6.4` |
| no graphics card | `pip install torch==2.9.1 torchaudio==2.9.1 --index-url https://download.pytorch.org/whl/cpu` |

and then `pip install -e .`. Without the first command Windows gets a PyTorch that cannot use the card. pip also installs about 80 packages that MertVox does not use. Then run `mertvox setup`. AMD has its own [PyTorch for Windows](https://rocm.docs.amd.com/projects/radeon-ryzen/en/latest/docs/install/installrad/windows/install-pytorch.html) (Python 3.12, version 2.9.1); nobody has tried it with MertVox yet.

</details>

## Speed

Measured on one Mac (M5 Pro), with other programs open. Speed is seconds of speech per second of work, so more than 1 is faster than real time.

| | Version 0.6.0 | Since 0.7.0 |
|---|---|---|
| One reading | 0.85 | about 3.5 |
| Three readings of a text, made together (the default) | 0.85 | about 6 |
| Graphics memory | 12.7 GB | about 6 GB |
| Loading | 9-19 s | 3-6 s |
| Only the processor | 0.16 | 0.3-0.5 |

There are no numbers for NVIDIA or AMD cards yet; if you have one, please open an issue with yours. The settings of the voices did not change, but the new engine rounds differently, so the same seed gives another reading than in 0.6.0. `MertVox(original=True)` in Python still runs the old way.

## The studio

Type `mertvox`, write a text and press Enter. You see the progress of every take, and then each take as a sound wave with its pauses. Listen and keep the best one.

![Three takes with their progress and their sound waves](docs/studio-reading.png)

- `/` opens the menu of commands. Choose with ↑ ↓ and Enter.
- `/voice` shows the voices; the space key plays one before you choose it.
- ↑ brings back an earlier text, Ctrl-C stops a reading.

The model stays loaded, so the next text starts at once. Everything else is in `/help` and in the [guide](guides/en.md).

## One command, or Python

```bash
mertvox say "I still have the tape." --lang en --takes 3
```

```python
import soundfile as sf
from mertvox import MertVox

engine = MertVox("en")
sf.write("story.wav", engine.say("I still have the tape.", voice="en", seed=1), engine.sample_rate)
```

`mertvox voices` lists the 34 voices. A path to your own clean 5-15 second wav also works as a voice. Use only voices you have permission to use.

## Languages

| Language | Status |
|---|---|
| Turkish | tuned, rated by a listener |
| English | own voice and five more: `zelya`, `nerisa`, `velmira`, `corvan`, `kaelor`; checked by software, not yet rated by native speakers |
| Spanish (Latin America), Portuguese (Brazil), German, French, Italian, Arabic, Japanese, Indonesian | own voice; software found 97-100 % of the words right in three readings; not yet rated by native speakers |
| Russian | own voice; 100, 100 and 92 % of the words right |
| Chinese (Mandarin) | own voice; one of three readings was completely right, two broke. Make more takes and check them |
| 18 more languages of VoxCPM2 | not tested here |

Native speakers are welcome: open an issue and say how it sounds, or correct the guide in your language. The guides were translated by AI.

## Limits

- It is not at the level of the best commercial voices. In our blind tests one listener called 91 of 250 readings human-like; a leading commercial voice got 36 of 36.
- Emotion varies from take to take, and some takes pause in the wrong place. A take that is much longer than the others usually has a broken end; the program says so.
- One reading is limited to 600 characters, or 300 in Arabic, Japanese, Chinese and similar scripts. Split longer texts at a paragraph.
- The model adds a soft hiss in some languages. MertVox removes it by default, together with the hum in long pauses. Turkish does not need it.
- The three male voices for Turkish, `varen`, `orvan` and `savrin`, are new since version 0.6.0. Software found every word right in all 18 readings of two texts. One listener called them good, but too fast and still recognisable as AI; the pauses are longer since then. A fourth voice, `denvar`, was removed in 0.8.0 because it sounded like a machine. The donors are not Turkish speakers, so a slight accent is possible. `savrin` hisses more than the other two.
- Since version 0.9.0 `varen` has small weights of its own (72 MB) that learned from recorded Turkish conversations. In two blind pairs one listener chose them both times, and called the difference small; for `savrin` the old weights were as good, so the other voices did not change.
- The five named English voices, `zelya`, `nerisa`, `velmira` (women), `corvan` and `kaelor` (men), are new in version 0.10.0. Software found no lost words, no jumps in pitch and no pause over 2.2 seconds in 198 of 200 readings of nine texts. **Nobody has judged them by ear yet.**
- Since version 0.10.1 the English voices `en` and `en-sad` read more steadily: software found 58 of 60 readings of four texts in order, the other two had one pause that was too long. Nobody has judged the change by ear yet.
- The sad voices (`en-sad` and so on) are still a little dull and tired. They are being improved.

## Improve it

[LESSONS.md](LESSONS.md) says what was tried and what failed, so you do not repeat it. [TRAINING.md](TRAINING.md) shows how to train on your own recordings. [AGENTS.md](AGENTS.md) is a step-by-step guide for AI assistants. Tests: `python -m unittest discover -s tests`.

## Responsible use

Do not imitate a real person without permission. Tell your listeners that the voice is made by AI.

## Credits and licence

Apache-2.0, copyright 2026 Mert Türedü. MertVox builds on [VoxCPM2](https://huggingface.co/openbmb/VoxCPM2) by OpenBMB and, for Turkish, English, Portuguese, French and Italian, on a third-party Turkish adapter at strength 0.3. The weights of `varen` learned from the Tuhaf Gelecek podcast (CC BY 4.0), Basis Conversations 1500 and the Antalia voice corpus (CC BY 4.0). These and the voice recordings are credited in [NOTICE](NOTICE); keep that file when you share your version, and read it before you decide whether the adapter fits your use.
