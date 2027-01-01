# MertVox ガイド

[English](en.md) · [Türkçe](tr.md) · [Español](es.md) · [Português](pt.md) · [Deutsch](de.md) · [Français](fr.md) · [Italiano](it.md) · [Русский](ru.md) · [العربية](ar.md) · [日本語](ja.md) · [中文](zh.md) · [Bahasa Indonesia](id.md)

MertVox は、短い物語を人が語るように読み上げます。12 の言語に対応し、すべて自分のパソコンで無料で動きます。

## 必要なもの

|  |  |
|---|---|
| パソコン | Apple シリコン搭載の Mac（メモリ 24 GB で確認済み）。NVIDIA のグラフィックボードでも動く見込みですが、まだ試していません。 |
| Python | バージョン 3.10、3.11、3.12 のいずれか |
| ダウンロード | 約 5.7 GB（最初の 1 回だけ） |
| アカウント | 無料の Hugging Face アカウント |

## インストール

1. [モデルのページ](https://huggingface.co/mertturedu/mertvox)を開いてログインし、利用条件に同意します。この作業は 1 回だけです。
2. 次に、この行をターミナルにコピーします。

```bash
git clone https://github.com/mertturedu/mertvox && cd mertvox
python3.12 -m venv .venv && source .venv/bin/activate
pip install -e .
hf auth login
mertvox check
```

**Windows や Linux の場合：** [お使いのシステム用のコマンド](../README.md#install)（英語のページ）を使ってください。うまく動かないときは `mertvox doctor` を実行します。

`mertvox check` はモデルをダウンロードし、試しに読み上げて `OK` と表示します。

新しいターミナルを開くたびに、まずフォルダに移動して環境を有効にします。

```bash
cd mertvox && source .venv/bin/activate
```

## スタジオ

このコマンドで開きます。

```bash
mertvox
```

文章を書いて Enter を押します。MertVox が 3 回読み上げ、最初のテイクを再生します。テイクごとに聞こえ方が違うので、聞き比べて一番良いものを選んでください。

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
| `denvar` | トルコ語。若く明るい男性の声。この4つの声はバージョン0.6.0で新しくなりました |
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
| `ACCESS NEEDED` | モデルのページで利用条件に同意し、`hf auth login` を実行します。 |
| `NO CONNECTION` | インターネット接続を確認して、もう一度試します。止まったダウンロードは続きから再開します。 |
| `out of memory` | ほかの重いプログラムを閉じて、もう一度試します。 |
| `command not found: mertvox` | 環境を有効にします：`source .venv/bin/activate` |
| `the end may be broken` | このテイクはほかよりずっと長くなっています。`/again` で作り直してください。 |

## 知っておいてほしいこと

品質はテイクごとに変わり、最も優れた市販の音声には及びません。トルコ語の声は 1 人の聞き手が評価しました。ほかの言語は、まだ母語話者の評価を受けていません。

この声は AI が作ったものです。聞く人にそのことを伝え、許可なく実在の人をまねないでください。

出典とライセンス：[NOTICE](../NOTICE) · [LICENSE](../LICENSE)
