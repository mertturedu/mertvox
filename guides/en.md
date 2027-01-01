# MertVox guide

[English](en.md) · [Türkçe](tr.md) · [Español](es.md) · [Português](pt.md) · [Deutsch](de.md) · [Français](fr.md) · [Italiano](it.md) · [Русский](ru.md) · [العربية](ar.md) · [日本語](ja.md) · [中文](zh.md) · [Bahasa Indonesia](id.md)

MertVox reads short stories aloud the way a person tells them, in 12 languages. Everything runs on your own computer, free of charge.

## What you need

|  |  |
|---|---|
| Computer | Apple Silicon Mac, tested with 24 GB of memory. NVIDIA graphics cards should work but are not tested yet. |
| Python | Version 3.10, 3.11 or 3.12 |
| Download | About 5.7 GB, only once |
| Account | A free Hugging Face account |

## Install

1. Open the [model page](https://huggingface.co/mertturedu/mertvox), log in and accept the conditions. You do this only once.
2. Then copy these lines into the terminal:

```bash
git clone https://github.com/mertturedu/mertvox && cd mertvox
python3.12 -m venv .venv && source .venv/bin/activate
pip install -e .
hf auth login
mertvox check
```

**Windows or Linux?** Use the [commands for your system](../README.md#install). If something does not work, run `mertvox doctor`.

`mertvox check` downloads the model, makes a test reading and prints `OK`.

In every new terminal window, go to the folder and switch the environment on first:

```bash
cd mertvox && source .venv/bin/activate
```

## The studio

Open it with this command:

```bash
mertvox
```

Write a text and press Enter. MertVox reads it three times and plays the first take. Every take sounds different: listen and keep the best one.

Commands start with `/`:

| Command | What it does |
|---|---|
| `/help` | shows all commands |
| `/lang` | chooses the language: `/lang es` |
| `/voice` | shows the voices and chooses one: `/voice 2` or `/voice joy` |
| `/hear` | plays a voice before you use it: `/hear joy` |
| `/takes` | sets the number of takes: `/takes 6` |
| `/again` | reads the last text again and makes new takes |
| `/play` | plays a take: `/play 2` |
| `/stop` | stops the sound |
| `/open` | opens the folder with the wav files |
| `/file` | reads a text file: `/file story.txt` |
| `/set` | shows and changes all settings |
| `/clear` | clears the screen |
| `/quit` | closes the studio |

## Voices

| Voice | Style |
|---|---|
| `narrator` | Turkish, a sad and close storyteller |
| `chat` | Turkish, relaxed, like talking to a friend |
| `joy` | Turkish, cheerful |
| `varen` | Turkish, a deep and clear man |
| `orvan` | Turkish, a man with a clean, even voice |
| `savrin` | Turkish, a warm and lively man |
| `denvar` | Turkish, a younger, bright man; these four voices are new in version 0.6.0 |
| `en` `es` `pt` `de` `fr` `it` `ru` `ar` `ja` `zh` `id` | the speaking style of a native reader; chosen automatically for the language |
| `en-sad` `es-sad` `pt-sad` `de-sad` `fr-sad` `it-sad` `ru-sad` `ar-sad` `ja-sad` `zh-sad` `id-sad` | sad, for quiet stories; new, and still a little dull |
| `donor` | a plain English recording, used for every other language |

You can also use a clean recording of 5 to 15 seconds: `/voice my-recording.wav`. Use only voices you have permission to use.

## Without the studio

One command makes the same readings, for example from your own scripts:

```bash
mertvox say "I still have the tape. Your grandpa's laughing at something, way off camera." --lang en --takes 3
```

The wav files are in the folder `output`.

## Tips

- Write the way people speak: short sentences and normal punctuation.
- Choose a voice that fits the feeling of the text. This changes the result the most.
- Make 6 takes of an important text and drop the ones with odd pauses.
- One text can have 600 characters, or 300 in Arabic, Japanese and Chinese. Split longer texts at a paragraph.

## If something goes wrong

| Message | What to do |
|---|---|
| `ACCESS NEEDED` | Accept the conditions on the model page, then run `hf auth login`. |
| `NO CONNECTION` | Check the internet connection and try again. A stopped download continues. |
| `out of memory` | Close other large programs and try again. |
| `command not found: mertvox` | Switch the environment on: `source .venv/bin/activate` |
| `the end may be broken` | This take is much longer than the others. Make new ones with `/again`. |

## Good to know

The quality changes from take to take and is not at the level of the best commercial voices. The Turkish voices were rated by one listener. No native speaker has rated the other languages yet.

The voice is made by AI: tell your listeners, and do not imitate a real person without permission.

Sources and licence: [NOTICE](../NOTICE) · [LICENSE](../LICENSE)
