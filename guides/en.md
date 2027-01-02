# MertVox guide

[English](en.md) · [Türkçe](tr.md) · [Español](es.md) · [Português](pt.md) · [Deutsch](de.md) · [Français](fr.md) · [Italiano](it.md) · [Русский](ru.md) · [العربية](ar.md) · [日本語](ja.md) · [中文](zh.md) · [Bahasa Indonesia](id.md)

MertVox reads short stories aloud the way a person tells them, in 12 languages. Everything runs on your own computer, free of charge.

## What you need

|  |  |
|---|---|
| Computer | A Mac with an Apple chip (tested, 24 GB of memory), or a Windows or Linux PC, best with an NVIDIA card (should work, not tested with the real voice yet) |
| Space | About 10 GB on the disk. The voice model (5.2 GB) is downloaded only once |
| Account | A free Hugging Face account |

## Install

1. Open the terminal. **Mac:** press ⌘ and space, type `Terminal`, press Enter. **Windows:** press the Windows key, type `PowerShell`, press Enter. **Linux:** press Ctrl, Alt and T.
2. Copy the line for your computer into it and press Enter:

**macOS, Linux**

```bash
curl -fsSL https://raw.githubusercontent.com/mertturedu/mertvox/main/install.sh | sh
```

**Windows**

```powershell
irm https://raw.githubusercontent.com/mertturedu/mertvox/main/install.ps1 | iex
```

This takes a few minutes. It brings its own Python and the right PyTorch for your graphics card, and needs no administrator rights. [Other ways to install](../README.md#other-ways-to-install).

3. Open a **new** terminal window and type:

```bash
mertvox
```

## The first start

MertVox leads you through three steps. You do this only once:

1. **Log in** to Hugging Face with your browser. The account is free.
2. **Accept the conditions** on the page that opens: press "Agree and access repository".
3. **Download** the voice model. A bar shows how much is left. You can stop with Ctrl-C; `mertvox setup` continues later.

![The start of MertVox in the terminal](../docs/studio-start.png)

## The studio

Write a text and press Enter. MertVox reads it three times and plays the first take. Every take sounds different: listen and keep the best one. A bar shows the progress of every take. Then each take appears as a sound wave with its length, and you can see the pauses.

![Three takes with their progress and their sound waves](../docs/studio-reading.png)

| Key | What it does |
|---|---|
| `/` | opens the menu of commands: choose with ↑ ↓ and Enter |
| `↑` | brings back an earlier text |
| `Space` | plays a voice in the list of `/voice` |
| `Ctrl-C` | stops a reading; twice: closes the studio |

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
| `/setup` | gets the voice model: login, conditions, download |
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
| `zelya` | English, a young, bright and quick woman |
| `nerisa` | English, a calm and clear woman |
| `velmira` | English, a woman with an even, British voice |
| `corvan` | English, a man with a deep, firm voice |
| `kaelor` | English, a man with a soft, warm voice |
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
| `ACCESS NEEDED` | Type `/setup` in the studio, or run `mertvox setup`. |
| `NO CONNECTION` | Check the internet connection and try again. A stopped download continues. |
| `out of memory` | Close other large programs and try again. |
| `command not found: mertvox` | Open a new terminal window. If that does not help, run the line from the installation again. |
| `the end may be broken` | This take is much longer than the others. Make new ones with `/again`. |
| anything else | Run `mertvox doctor`: it finds the problem and says how to solve it. |

## Update and remove

To update, run the line from the installation again. To remove MertVox:

```bash
uv tool uninstall mertvox
```

The voice model is in the folder `~/.cache/huggingface`. Delete the folder `models--mertturedu--mertvox` in `hub` to get the space back.

## Good to know

The quality changes from take to take and is not at the level of the best commercial voices. The Turkish voices were rated by one listener. No native speaker has rated the other languages yet.

The voice is made by AI: tell your listeners, and do not imitate a real person without permission.

Sources and licence: [NOTICE](../NOTICE) · [LICENSE](../LICENSE)
