# MertVox ガイド

[English](en.md) · [Türkçe](tr.md) · [Español](es.md) · [Português](pt.md) · [Deutsch](de.md) · [Français](fr.md) · [Italiano](it.md) · [Русский](ru.md) · [العربية](ar.md) · [日本語](ja.md) · [中文](zh.md) · [Bahasa Indonesia](id.md)

MertVox は、短い物語を人が語るように読み上げます。12 の言語に対応し、すべて自分のパソコンで無料で動きます。

## 必要なもの

|  |  |
|---|---|
| パソコン | Apple チップ搭載の Mac（メモリ 24 GB で確認済み）、または Windows か Linux のパソコン。NVIDIA のカードがあると最適です（動く見込みですが、本物の声ではまだ試していません） |
| 空き容量 | ディスクに約 10 GB。音声モデル（5.2 GB）のダウンロードは 1 回だけです |
| アカウント | 無料の Hugging Face アカウント |

## インストール

1. ターミナルを開きます。**Mac:** ⌘ とスペースを押し、`Terminal` と入力して Enter。**Windows:** Windows キーを押し、`PowerShell` と入力して Enter。**Linux:** Ctrl と Alt と T を押します。
2. お使いのパソコン用の行をコピーして貼り付け、Enter を押します。

**macOS, Linux**

```bash
curl -fsSL https://raw.githubusercontent.com/mertturedu/mertvox/main/install.sh | sh
```

**Windows**

```powershell
irm https://raw.githubusercontent.com/mertturedu/mertvox/main/install.ps1 | iex
```

数分かかります。専用の Python と、グラフィックボードに合う PyTorch も一緒に入ります。管理者権限は不要です。[ほかのインストール方法](../README.md#other-ways-to-install)（英語のページ）。

3. **新しい**ターミナルを開いて、こう入力します。

```bash
mertvox
```

## 最初の起動

MertVox が 3 つの手順を案内します。この作業は 1 回だけです。

1. ブラウザで Hugging Face に**ログイン**します。アカウントは無料です。
2. 開いたページで**利用条件に同意**します。"Agree and access repository" を押してください。
3. 音声モデルを**ダウンロード**します。残りの量はバーで分かります。Ctrl-C で止めても、`mertvox setup` で続きから再開できます。

![ターミナルでの MertVox の起動画面](../docs/studio-start.png)

## スタジオ

文章を書いて Enter を押します。MertVox が 3 回読み上げ、最初のテイクを再生します。テイクごとに聞こえ方が違うので、聞き比べて一番良いものを選んでください。 テイクごとの進み具合がバーで表示されます。終わると、それぞれのテイクが長さと音の波形で表示され、間の位置も見えます。

![3 つのテイクの進み具合と音の波形](../docs/studio-reading.png)

| キー | はたらき |
|---|---|
| `/` | コマンドのメニューを開く。↑ ↓ と Enter で選ぶ |
| `↑` | 前の文章を呼び出す |
| `Space` | `/voice` の一覧で声を再生する |
| `Ctrl-C` | 読み上げを止める。2 回押すとスタジオを閉じる |

コマンドは `/` で始まります。

| コマンド | はたらき |
|---|---|
| `/help` | すべてのコマンドを表示する |
| `/lang` | 言語を選ぶ：`/lang es` |
| `/voice` | 声の一覧を表示して選ぶ：`/voice 2` または `/voice joy` |
| `/hear` | 使う前に声を聞く：`/hear joy` |
| `/takes` | テイクの数を決める：`/takes 6` |
| `/again` | 最後の文章をもう一度読み、新しいテイクを作る |
| `/play` | テイクを再生する：`/play 2` |
| `/stop` | 音を止める |
| `/open` | wav ファイルのフォルダを開く |
| `/file` | テキストファイルを読む：`/file story.txt` |
| `/set` | すべての設定を表示して変更する |
| `/setup` | 音声モデルを用意する：ログイン、利用条件、ダウンロード |
| `/clear` | 画面を消去する |
| `/quit` | スタジオを閉じる |

## 声

| 声 | 話し方 |
|---|---|
| `narrator` | トルコ語。悲しげで、そばで語るような声 |
| `chat` | トルコ語。友だちと話すような、くつろいだ声 |
| `joy` | トルコ語。明るい声 |
| `varen` | トルコ語。低くはっきりした男性の声 |
| `orvan` | トルコ語。澄んだ落ち着きのある男性の声 |
| `savrin` | トルコ語。温かく生き生きした男性の声 |
| `zelya` | 英語。若く明るく、テンポのよい女性の声 |
| `nerisa` | 英語。落ち着いた、はっきりした女性の声 |
| `velmira` | 英語。なめらかで安定した、イギリス英語の女性の声 |
| `corvan` | 英語。低く力強い男性の声 |
| `kaelor` | 英語。やわらかく温かい男性の声 |
| `en` `es` `pt` `de` `fr` `it` `ru` `ar` `ja` `zh` `id` | その言語を母語とする読み手の話し方。言語に合わせて自動で選ばれます |
| `en-sad` `es-sad` `pt-sad` `de-sad` `fr-sad` `it-sad` `ru-sad` `ar-sad` `ja-sad` `zh-sad` `id-sad` | 悲しい声。静かな物語向け。新しい声で、まだ少しこもっています |
| `donor` | 英語のふつうの録音。ほかのすべての言語で使われます |

5〜15 秒のきれいな録音も使えます：`/voice my-recording.wav`。使う許可を得た声だけを使ってください。

## スタジオを使わない場合

1 つのコマンドで同じ読み上げができます。自分のプログラムからも使えます。

```bash
mertvox say "明日の朝は早く出かけます。天気もよさそうです。" --lang ja --takes 3
```

wav ファイルは `output` フォルダに入ります。

## コツ

- 話すように書きます。短い文と、ふつうの句読点が向いています。
- 文章の気持ちに合う声を選びます。結果が一番大きく変わります。
- 大切な文章はテイクを 6 つ作り、間が不自然なものを除きます。
- 1 つの文章は 600 文字までです。アラビア語、日本語、中国語は 300 文字までです。長い文章は段落で分けてください。

## うまくいかないとき

| メッセージ | 対処 |
|---|---|
| `ACCESS NEEDED` | スタジオで `/setup` と入力するか、`mertvox setup` を実行します。 |
| `NO CONNECTION` | インターネット接続を確認して、もう一度試します。止まったダウンロードは続きから再開します。 |
| `out of memory` | ほかの重いプログラムを閉じて、もう一度試します。 |
| `command not found: mertvox` | 新しいターミナルを開きます。それでもだめなら、インストールの行をもう一度実行します。 |
| `the end may be broken` | このテイクはほかよりずっと長くなっています。`/again` で作り直してください。 |
| そのほか | `mertvox doctor` を実行します。問題を見つけて、直し方を教えてくれます。 |

## 更新と削除

更新するには、インストールの行をもう一度実行します。MertVox を削除するには：

```bash
uv tool uninstall mertvox
```

音声モデルは `~/.cache/huggingface` フォルダにあります。容量を空けるには、`hub` の中の `models--mertturedu--mertvox` フォルダを削除します。

## 知っておいてほしいこと

品質はテイクごとに変わり、最も優れた市販の音声には及びません。トルコ語の声は 1 人の聞き手が評価しました。ほかの言語は、まだ母語話者の評価を受けていません。

この声は AI が作ったものです。聞く人にそのことを伝え、許可なく実在の人をまねないでください。

出典とライセンス：[NOTICE](../NOTICE) · [LICENSE](../LICENSE)
