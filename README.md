# MertVox

Text to speech that reads short stories the way a person tells them. Tuned for **Turkish**, by **Mert Türedü**.

[Listen to the samples](https://mertturedu.github.io/mertvox/) · [Model on Hugging Face](https://huggingface.co/mertturedu/mertvox) · [Try it in Google Colab](https://colab.research.google.com/github/mertturedu/mertvox/blob/main/demo.ipynb) · [Türkçe](README.tr.md)

MertVox is a recipe on top of two open models, not a model trained from scratch: [VoxCPM2](https://huggingface.co/openbmb/VoxCPM2) (OpenBMB) plus 30 % of the [Trendyol-TTS](https://huggingface.co/Trendyol/Trendyol-TTS) Turkish adapter, with voices and settings chosen in blind listening tests.

## What you need

| | |
|---|---|
| Computer | Apple Silicon Mac. Tested on an M5 Pro with 24 GB of memory; less memory is not tested. NVIDIA GPUs should work but are **not tested yet**. |
| Python | 3.10, 3.11 or 3.12 |
| Download | about 5.7 GB: 5.1 GB of models and 0.6 GB of Python packages (more on Linux with NVIDIA) |
| Account | none |

## Install and speak

```bash
git clone https://github.com/mertturedu/mertvox && cd mertvox
python3.12 -m venv .venv && source .venv/bin/activate && pip install -e .
mertvox check
```

`check` downloads the models once, makes a reading and prints `OK`. Then:

```bash
mertvox say "Anahtarı masada bıraktım. Döndüğümde yerinde yoktu." --takes 3
```

You get three wav files in `output/`. They differ on purpose: listen and keep the best one.

From Python:

```python
import soundfile as sf
from mertvox import MertVox

engine = MertVox("tr")
sf.write("story.wav", engine.say("Anahtarı masada bıraktım.", voice="narrator", seed=1), engine.sample_rate)
```

## Voices

| Name | Style |
|---|---|
| `narrator` | sad, close storyteller (default for Turkish) |
| `chat` | relaxed, talking to a friend |
| `joy` | cheerful |
| `donor` | plain English recording (default for other languages) |

You can also give the path of your own clean 5-15 second wav: `--voice me.wav`. Use only voices you have permission to use.

## Tips for a good reading

- Write the way people speak: short sentences, normal punctuation, one small story.
- Match the voice to the feeling of the text. This changes the result more than any setting.
- Make 6 takes for anything important. Drop the ones with odd pauses.
- Leave the settings alone. They are the ones that won; see [LESSONS.md](LESSONS.md).

## Languages

VoxCPM2 lists 30 languages. Only Turkish was tuned and judged by ear. In a small automatic check (one reading each) English, German and French had every word right and Spanish had one unclear word, but nobody has rated how natural they sound, so treat every language except Turkish as **experimental**: `mertvox say "I still have the tape." --lang en`.

## Limits

- It is not at the level of the best commercial voices. In our blind tests one listener called 91 of 250 readings human-like; a leading commercial voice got 36 of 36.
- Emotion varies from take to take, and some takes pause in the wrong place.
- One reading is limited to 1,200 characters. Split longer texts at a paragraph.

## Improve it

[LESSONS.md](LESSONS.md) says what was tried and what failed, so you do not repeat it. [TRAINING.md](TRAINING.md) shows how to train on your own recordings. [AGENTS.md](AGENTS.md) is a step-by-step guide for AI assistants.

## Responsible use

Do not imitate a real person without permission. Tell your listeners that the voice is made by AI.

## Licence

Apache-2.0, copyright 2026 Mert Türedü. The models and voice recordings it builds on are credited in [NOTICE](NOTICE); keep that file when you share your version. Trendyol describes its model as a research release trained on a private dataset, so check that it fits your use.
