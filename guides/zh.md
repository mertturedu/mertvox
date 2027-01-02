# MertVox 使用指南

[English](en.md) · [Türkçe](tr.md) · [Español](es.md) · [Português](pt.md) · [Deutsch](de.md) · [Français](fr.md) · [Italiano](it.md) · [Русский](ru.md) · [العربية](ar.md) · [日本語](ja.md) · [中文](zh.md) · [Bahasa Indonesia](id.md)

MertVox 能像真人讲故事一样朗读短篇故事，支持 12 种语言。一切都在你自己的电脑上免费运行。

## 你需要什么

|  |  |
|---|---|
| 电脑 | 搭载 Apple 芯片的 Mac（已测试，24 GB 内存），或 Windows、Linux 电脑，最好带 NVIDIA 显卡（应该可以运行，但还没有用真实语音测试过） |
| 空间 | 磁盘约 10 GB。语音模型（5.2 GB）只需下载一次 |
| 账号 | 免费的 Hugging Face 账号 |

## 安装

1. 打开终端。**Mac:** 按 ⌘ 和空格，输入 `Terminal`，按回车。**Windows:** 按 Windows 键，输入 `PowerShell`，按回车。**Linux:** 同时按 Ctrl、Alt 和 T。
2. 把适合你电脑的那一行复制进去，按回车：

**macOS, Linux**

```bash
curl -fsSL https://raw.githubusercontent.com/mertturedu/mertvox/main/install.sh | sh
```

**Windows**

```powershell
irm https://raw.githubusercontent.com/mertturedu/mertvox/main/install.ps1 | iex
```

需要几分钟。它会自带 Python 和适合你显卡的 PyTorch，不需要管理员权限。[其他安装方式](../README.md#other-ways-to-install)（英文页面）。

3. 打开一个**新的**终端窗口，输入：

```bash
mertvox
```

## 第一次启动

MertVox 会带你完成三个步骤，只需做一次：

1. 用浏览器**登录** Hugging Face。账号免费。
2. 在打开的页面上**接受条款**：点击 "Agree and access repository"。
3. **下载**语音模型。进度条会显示还剩多少。可以用 Ctrl-C 停止，之后用 `mertvox setup` 继续。

![MertVox 在终端里的启动画面](../docs/studio-start.png)

## 工作室

写下一段文字，按回车键。MertVox 会朗读三遍，并播放第一个版本。每个版本听起来都不一样：听一听，留下最好的。 每次朗读都有一个进度条。完成后，每次朗读会显示为一条声波和它的时长，连停顿也能看到。

![三次朗读的进度和声波](../docs/studio-reading.png)

| 按键 | 作用 |
|---|---|
| `/` | 打开命令菜单：用 ↑ ↓ 和回车选择 |
| `↑` | 找回之前的文字 |
| `Space` | 在 `/voice` 列表中试听声音 |
| `Ctrl-C` | 停止朗读；按两次关闭工作室 |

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
| `/setup` | 获取语音模型：登录、条款、下载 |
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
| `zelya` | 英语，年轻明亮、语速较快的女声 |
| `nerisa` | 英语，平静清晰的女声 |
| `velmira` | 英语，平稳的英式口音女声 |
| `corvan` | 英语，低沉坚定的男声 |
| `kaelor` | 英语，柔和温暖的男声 |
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
| `ACCESS NEEDED` | 在工作室里输入 `/setup`，或运行 `mertvox setup`。 |
| `NO CONNECTION` | 检查网络连接，再试一次。中断的下载会继续。 |
| `out of memory` | 关闭其他占用内存较多的程序，再试一次。 |
| `command not found: mertvox` | 打开一个新的终端窗口。如果还不行，请再次运行安装的那一行。 |
| `the end may be broken` | 这个版本比其他的长很多。用 `/again` 重新生成。 |
| 其他问题 | 运行 `mertvox doctor`：它会找出问题并告诉你怎么解决。 |

## 更新和卸载

要更新，请再次运行安装的那一行。要卸载 MertVox：

```bash
uv tool uninstall mertvox
```

语音模型在 `~/.cache/huggingface` 文件夹里。删除其中 `hub` 里的 `models--mertturedu--mertvox` 文件夹即可腾出空间。

## 需要了解

每个版本的质量会有变化，还达不到最好的商业语音的水平。土耳其语的声音由一位听众评过分。其他语言还没有母语者评过分。中文是目前最弱的语言，请多生成几个版本。

声音由人工智能生成：请告诉你的听众，未经许可不要模仿真实的人。

来源与许可：[NOTICE](../NOTICE) · [LICENSE](../LICENSE)
