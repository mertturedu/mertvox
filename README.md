# MertVox

Text to speech that reads short stories the way a person tells them. **12 languages**, by **Mert Türedü**.

[Listen to the samples](https://mertturedu.github.io/mertvox/) · [Model on Hugging Face](https://huggingface.co/mertturedu/mertvox) · [Try it in Google Colab](https://colab.research.google.com/github/mertturedu/mertvox/blob/main/demo.ipynb)

**Guide in your language:** [English](guides/en.md) · [Türkçe](guides/tr.md) · [Español](guides/es.md) · [Português](guides/pt.md) · [Deutsch](guides/de.md) · [Français](guides/fr.md) · [Italiano](guides/it.md) · [Русский](guides/ru.md) · [العربية](guides/ar.md) · [日本語](guides/ja.md) · [中文](guides/zh.md) · [Bahasa Indonesia](guides/id.md)

## Install

You need an Apple Silicon Mac (tested with 24 GB of memory; NVIDIA GPUs should work but are **not tested yet**), Python 3.10-3.12, 5.7 GB of downloads and a free Hugging Face account.

Open the [model page](https://huggingface.co/mertturedu/mertvox), log in and accept the access conditions once. Then:

```bash
git clone https://github.com/mertturedu/mertvox && cd mertvox
python3.12 -m venv .venv && source .venv/bin/activate && pip install -e .
hf auth login
mertvox check
```

No Python 3.12? With [uv](https://docs.astral.sh/uv/) run `uv venv --python 3.12 .venv`, activate it, then `uv pip install -e .`. `hf` and `mertvox` work only while `.venv` is active.

## The studio

Type `mertvox`. Write a text, choose a language and a voice, listen to the takes and keep the best one:

```text
╭─ ✳ MERTVOX STUDIO ────────────────────────────────────────────────────────────────────╮
│  Write a text, and it is read aloud. On this computer, free.                          │
│                                                                                       │
│  Try:   I still have the tape. Your grandpa's laughing at something, way off camera.  │
│  Help:  /help    Voices: /voice    Languages: /lang    Leave: /quit                   │
╰───────────────────────────────────────────────────────────────────────────────────────╯

  English · voice en · 3 takes · /help
› /lang tr
› /voice joy
› Yarın sabah erkenden çıkıyoruz, hava da güzel görünüyor.
› /play 2
```

The model stays loaded, so the next text starts at once. All commands: `/help`, or the [guide](guides/en.md).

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

`mertvox voices` lists the 30 voices. A path to your own clean 5-15 second wav also works as a voice. Use only voices you have permission to use.

## Languages

| Language | Status |
|---|---|
| Turkish | tuned, rated by a listener |
| English, Spanish (Latin America), Portuguese (Brazil), German, French, Italian, Arabic, Japanese, Indonesian | own voice; software found 97-100 % of the words right in three readings; not yet rated by native speakers |
| Russian | own voice; 100, 100 and 92 % of the words right |
| Chinese (Mandarin) | own voice; one of three readings was completely right, two broke. Make more takes and check them |
| 18 more languages of VoxCPM2 | not tested here |

Native speakers are welcome: open an issue and say how it sounds, or correct the guide in your language. The guides were translated by AI.

## Limits

- It is not at the level of the best commercial voices. In our blind tests one listener called 91 of 250 readings human-like; a leading commercial voice got 36 of 36.
- Emotion varies from take to take, and some takes pause in the wrong place. A take that is much longer than the others usually has a broken end; the program says so.
- One reading is limited to 600 characters, or 300 in Arabic, Japanese, Chinese and similar scripts. Split longer texts at a paragraph.
- The model adds a soft hiss in some languages. MertVox removes it by default, together with the hum in long pauses. Turkish does not need it.
- The four male voices for Turkish, `varen`, `orvan`, `savrin` and `denvar`, are new since version 0.6.0. Software found every word right in 24 of 24 readings of two texts. One listener called all four good, but too fast and still recognisable as AI; the pauses are longer since then. The donors are not Turkish speakers, so a slight accent is possible. `savrin` and `denvar` hiss more than the other two.
- The sad voices (`en-sad` and so on) are still a little dull and tired. They are being improved.

## Improve it

[LESSONS.md](LESSONS.md) says what was tried and what failed, so you do not repeat it. [TRAINING.md](TRAINING.md) shows how to train on your own recordings. [AGENTS.md](AGENTS.md) is a step-by-step guide for AI assistants. Tests: `python -m unittest discover -s tests`.

## Responsible use

Do not imitate a real person without permission. Tell your listeners that the voice is made by AI.

## Credits and licence

Apache-2.0, copyright 2026 Mert Türedü. MertVox builds on [VoxCPM2](https://huggingface.co/openbmb/VoxCPM2) by OpenBMB and, for Turkish, English, Portuguese, French and Italian, on a third-party Turkish adapter at strength 0.3. These and the voice recordings are credited in [NOTICE](NOTICE); keep that file when you share your version, and read it before you decide whether the adapter fits your use.
