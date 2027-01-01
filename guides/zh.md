# MertVox 使用指南

[English](en.md) · [Türkçe](tr.md) · [Español](es.md) · [Português](pt.md) · [Deutsch](de.md) · [Français](fr.md) · [Italiano](it.md) · [Русский](ru.md) · [العربية](ar.md) · [日本語](ja.md) · [中文](zh.md) · [Bahasa Indonesia](id.md)

MertVox 能像真人讲故事一样朗读短篇故事，支持 12 种语言。一切都在你自己的电脑上免费运行。

## 你需要什么

|  |  |
|---|---|
| 电脑 | 搭载 Apple 芯片的 Mac，已在 24 GB 内存上测试。NVIDIA 显卡应该可以使用，但尚未测试。 |
| Python | 3.10、3.11 或 3.12 版本 |
| 下载 | 约 5.7 GB，只需一次 |
| 账号 | 免费的 Hugging Face 账号 |

## 安装

1. 打开[模型页面](https://huggingface.co/mertturedu/mertvox)，登录并接受使用条件。只需做一次。
2. 然后把下面几行复制到终端：

```bash
git clone https://github.com/mertturedu/mertvox && cd mertvox
python3.12 -m venv .venv && source .venv/bin/activate
pip install -e .
hf auth login
mertvox check
```

**使用 Windows 或 Linux？** 请使用[适合您系统的命令](../README.md#install)（英文页面）。如果有问题，请运行 `mertvox doctor`。

`mertvox check` 会下载模型，试读一次，并显示 `OK`。

每次打开新的终端窗口，先进入文件夹并启用环境：

```bash
cd mertvox && source .venv/bin/activate
```

## 工作室

用这个命令打开：

```bash
mertvox
```

写下一段文字，按回车键。MertVox 会朗读三遍，并播放第一个版本。每个版本听起来都不一样：听一听，留下最好的。

命令以 `/` 开头：

| 命令 | 作用 |
|---|---|
| `/help` | 显示所有命令 |
| `/lang` | 选择语言：`/lang es` |
| `/voice` | 显示并选择声音：`/voice 2` 或 `/voice joy` |
| `/hear` | 使用前先试听一个声音：`/hear joy` |
| `/takes` | 设置版本数量：`/takes 6` |
| `/again` | 重新朗读上一段文字，生成新的版本 |
| `/play` | 播放一个版本：`/play 2` |
| `/stop` | 停止播放 |
| `/open` | 打开存放 wav 文件的文件夹 |
| `/file` | 朗读一个文本文件：`/file story.txt` |
| `/set` | 显示并修改所有设置 |
| `/clear` | 清空屏幕 |
| `/quit` | 关闭工作室 |

## 声音

| 声音 | 风格 |
|---|---|
| `narrator` | 土耳其语，悲伤而亲近的讲述者 |
| `chat` | 土耳其语，轻松，像和朋友聊天 |
| `joy` | 土耳其语，欢快 |
| `varen` | 土耳其语，低沉清晰的男声 |
| `orvan` | 土耳其语，干净平稳的男声 |
| `savrin` | 土耳其语，温暖生动的男声 |
| `denvar` | 土耳其语，较年轻明亮的男声；以上四个声音在 0.6.0 版中更新 |
| `en` `es` `pt` `de` `fr` `it` `ru` `ar` `ja` `zh` `id` | 母语朗读者的说话方式；会根据语言自动选择 |
| `en-sad` `es-sad` `pt-sad` `de-sad` `fr-sad` `it-sad` `ru-sad` `ar-sad` `ja-sad` `zh-sad` `id-sad` | 悲伤，适合安静的故事；新加入，听起来还有些沉闷 |
| `donor` | 普通的英语录音，用于其他所有语言 |

你也可以使用一段 5 到 15 秒的清晰录音：`/voice my-recording.wav`。只使用你已获得许可的声音。

## 不用工作室

一条命令就能完成同样的朗读，也可以在你自己的程序里使用：

```bash
mertvox say "明天早上我们很早出发，天气看起来也不错。" --lang zh --takes 3
```

wav 文件保存在 `output` 文件夹中。

## 小建议

- 像平时说话那样写：短句子，正常的标点。
- 选择符合文字情感的声音。这对结果影响最大。
- 重要的文字生成 6 个版本，去掉停顿奇怪的。
- 一段文字最多 600 个字符，阿拉伯语、日语和中文最多 300 个。更长的文字请按段落分开。

## 遇到问题时

| 提示信息 | 怎么办 |
|---|---|
| `ACCESS NEEDED` | 在模型页面接受使用条件，然后运行 `hf auth login`。 |
| `NO CONNECTION` | 检查网络连接，再试一次。中断的下载会继续。 |
| `out of memory` | 关闭其他占用内存较多的程序，再试一次。 |
| `command not found: mertvox` | 启用环境：`source .venv/bin/activate` |
| `the end may be broken` | 这个版本比其他的长很多。用 `/again` 重新生成。 |

## 需要了解

每个版本的质量会有变化，还达不到最好的商业语音的水平。土耳其语的声音由一位听众评过分。其他语言还没有母语者评过分。中文是目前最弱的语言，请多生成几个版本。

声音由人工智能生成：请告诉你的听众，未经许可不要模仿真实的人。

来源与许可：[NOTICE](../NOTICE) · [LICENSE](../LICENSE)
