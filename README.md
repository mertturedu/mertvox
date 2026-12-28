# MertVox

Text to speech that reads short stories the way a person tells them. **12 languages**, by **Mert Türedü**.

[Listen to the samples](https://mertturedu.github.io/mertvox/) · [Model on Hugging Face](https://huggingface.co/mertturedu/mertvox) · [Try it in Google Colab](https://colab.research.google.com/github/mertturedu/mertvox/blob/main/demo.ipynb) · [Türkçe](README.tr.md)

Turkish, English, Spanish, Portuguese, German, French, Italian, Russian, Arabic, Japanese, Chinese and Indonesian each have their own voice, and a second one for sad stories. The Turkish voices and settings were chosen in blind listening tests.

## What you need

| | |
|---|---|
| Computer | Apple Silicon Mac. Tested on an M5 Pro with 24 GB of memory; less memory is not tested. NVIDIA GPUs should work but are **not tested yet**. |
| Python | 3.10, 3.11 or 3.12 |
| Download | about 5.7 GB: 5.1 GB of models and 0.6 GB of Python packages (4.5 GB on Linux with NVIDIA) |
| Account | a free Hugging Face account, to accept the access conditions once |

## Install and speak

First open the [model page](https://huggingface.co/mertturedu/mertvox), log in and accept the access conditions. Then:

```bash
git clone https://github.com/mertturedu/mertvox && cd mertvox
python3.12 -m venv .venv && source .venv/bin/activate && pip install -e .
hf auth login
mertvox check
```

No Python 3.12? With [uv](https://docs.astral.sh/uv/) run `uv venv --python 3.12 .venv`, activate it, then `uv pip install -e .`. `hf` and `mertvox` work only while `.venv` is active.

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
| `en` `es` `pt` `de` `fr` `it` `ru` `ar` `ja` `zh` `id` | native speaking style, the default for that language |
| `en-sad` `es-sad` `pt-sad` `de-sad` `fr-sad` `it-sad` `ru-sad` `ar-sad` `ja-sad` `zh-sad` `id-sad` | sad, for quiet stories in that language. New: still a little dull and tired, being improved |
| `donor` | plain English recording (default for every other language) |

You can also give the path of your own clean 5-15 second wav: `--voice me.wav`. Use only voices you have permission to use.

## Tips for a good reading

- Write the way people speak: short sentences, normal punctuation, one small story.
- Match the voice to the feeling of the text. This changes the result more than any setting.
- Make 6 takes for anything important. Drop the ones with odd pauses.
- Leave the settings alone. They are the ones that won; see [LESSONS.md](LESSONS.md).

## Languages

`mertvox say "I still have the tape." --lang en`

| Language | Status |
|---|---|
| Turkish | tuned, rated by a listener |
| English, Spanish (Latin America), Portuguese (Brazil), German, French, Italian, Arabic, Japanese, Indonesian | own voice; software found 97-100 % of the words right in three readings; not yet rated by native speakers |
| Russian | own voice; 100, 100 and 92 % of the words right |
| Chinese (Mandarin) | own voice; one of three readings was completely right, two broke. Make more takes and check them |
| 18 more languages of VoxCPM2 | not tested here |

Native speakers are welcome: open an issue and say how it sounds.

## Limits

- It is not at the level of the best commercial voices. In our blind tests one listener called 91 of 250 readings human-like; a leading commercial voice got 36 of 36.
- Emotion varies from take to take, and some takes pause in the wrong place. A take that is much longer than the others usually has a broken end; the program prints `CHECK` for it.
- One reading is limited to 600 characters, or 300 in Arabic, Japanese, Chinese and similar scripts. Split longer texts at a paragraph.
- The model adds a soft hiss in some languages. MertVox removes it by default, together with the hum in long pauses. Turkish does not need it. `--no-clean` keeps the raw sound.

## Improve it

[LESSONS.md](LESSONS.md) says what was tried and what failed, so you do not repeat it. [TRAINING.md](TRAINING.md) shows how to train on your own recordings. [AGENTS.md](AGENTS.md) is a step-by-step guide for AI assistants.

## Responsible use

Do not imitate a real person without permission. Tell your listeners that the voice is made by AI.

## Credits and licence

Apache-2.0, copyright 2026 Mert Türedü. MertVox builds on [VoxCPM2](https://huggingface.co/openbmb/VoxCPM2) by OpenBMB and, for Turkish, English, Portuguese, French and Italian, on the [Trendyol-TTS](https://huggingface.co/Trendyol/Trendyol-TTS) adapter at strength 0.3. These and the voice recordings are credited in [NOTICE](NOTICE); keep that file when you share your version. Trendyol describes its model as a research release trained on a private dataset, so check that it fits your use.
