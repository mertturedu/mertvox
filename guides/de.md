# MertVox-Anleitung

[English](en.md) · [Türkçe](tr.md) · [Español](es.md) · [Português](pt.md) · [Deutsch](de.md) · [Français](fr.md) · [Italiano](it.md) · [Русский](ru.md) · [العربية](ar.md) · [日本語](ja.md) · [中文](zh.md) · [Bahasa Indonesia](id.md)

MertVox liest kurze Geschichten so vor, wie ein Mensch sie erzählt, in 12 Sprachen. Alles läuft kostenlos auf deinem eigenen Computer.

## Was du brauchst

|  |  |
|---|---|
| Computer | Mac mit Apple Silicon, getestet mit 24 GB Arbeitsspeicher. NVIDIA-Grafikkarten sollten funktionieren, sind aber noch nicht getestet. |
| Python | Version 3.10, 3.11 oder 3.12 |
| Download | Etwa 5,7 GB, nur einmal |
| Konto | Ein kostenloses Hugging-Face-Konto |

## Installation

1. Öffne die [Modellseite](https://huggingface.co/mertturedu/mertvox), melde dich an und akzeptiere die Bedingungen. Das ist nur einmal nötig.
2. Kopiere dann diese Zeilen ins Terminal:

```bash
git clone https://github.com/mertturedu/mertvox && cd mertvox
python3.12 -m venv .venv && source .venv/bin/activate
pip install -e .
hf auth login
mertvox check
```

**Windows oder Linux?** Nimm die [Befehle für dein System](../README.md#install) (englische Seite). Wenn etwas nicht funktioniert, starte `mertvox doctor`.

`mertvox check` lädt das Modell herunter, macht eine Testlesung und zeigt `OK` an.

Gehe in jedem neuen Terminalfenster zuerst in den Ordner und schalte die Umgebung ein:

```bash
cd mertvox && source .venv/bin/activate
```

## Das Studio

So öffnest du es:

```bash
mertvox
```

Schreib einen Text und drücke Enter. MertVox liest ihn dreimal und spielt die erste Aufnahme ab. Jede Aufnahme klingt anders: Hör sie dir an und behalte die beste.

Befehle beginnen mit `/`:

| Befehl | Was er tut |
|---|---|
| `/help` | zeigt alle Befehle |
| `/lang` | wählt die Sprache: `/lang es` |
| `/voice` | zeigt die Stimmen und wählt eine aus: `/voice 2` oder `/voice joy` |
| `/hear` | spielt eine Stimme vor, bevor du sie benutzt: `/hear joy` |
| `/takes` | legt die Zahl der Aufnahmen fest: `/takes 6` |
| `/again` | liest den letzten Text noch einmal und macht neue Aufnahmen |
| `/play` | spielt eine Aufnahme ab: `/play 2` |
| `/stop` | stoppt den Ton |
| `/open` | öffnet den Ordner mit den wav-Dateien |
| `/file` | liest eine Textdatei vor: `/file story.txt` |
| `/set` | zeigt und ändert alle Einstellungen |
| `/clear` | leert den Bildschirm |
| `/quit` | schließt das Studio |

## Stimmen

| Stimme | Art |
|---|---|
| `narrator` | Türkisch, traurig und nah erzählt |
| `chat` | Türkisch, entspannt, wie im Gespräch unter Freunden |
| `joy` | Türkisch, fröhlich |
| `varen` | Türkisch, tiefe und klare Männerstimme |
| `orvan` | Türkisch, saubere und gleichmäßige Männerstimme |
| `savrin` | Türkisch, warme und lebhafte Männerstimme |
| `denvar` | Türkisch, jüngere, helle Männerstimme; diese vier Stimmen sind neu in Version 0.6.0 |
| `en` `es` `pt` `de` `fr` `it` `ru` `ar` `ja` `zh` `id` | die Sprechweise einer Person mit dieser Muttersprache; wird passend zur Sprache automatisch gewählt |
| `en-sad` `es-sad` `pt-sad` `de-sad` `fr-sad` `it-sad` `ru-sad` `ar-sad` `ja-sad` `zh-sad` `id-sad` | traurig, für ruhige Geschichten; neu und noch etwas dumpf |
| `donor` | eine schlichte englische Aufnahme, für alle anderen Sprachen |

Du kannst auch eine saubere Aufnahme von 5 bis 15 Sekunden verwenden: `/voice my-recording.wav`. Nimm nur Stimmen, für die du eine Erlaubnis hast.

## Ohne das Studio

Ein einziger Befehl macht dieselben Aufnahmen, zum Beispiel aus eigenen Programmen:

```bash
mertvox say "Morgen früh fahren wir los, und das Wetter sieht gut aus." --lang de --takes 3
```

Die wav-Dateien liegen im Ordner `output`.

## Tipps

- Schreib, wie man spricht: kurze Sätze und normale Zeichensetzung.
- Wähle eine Stimme, die zum Gefühl des Textes passt. Das verändert das Ergebnis am meisten.
- Mach von wichtigen Texten 6 Aufnahmen und sortiere die mit seltsamen Pausen aus.
- Ein Text darf 600 Zeichen haben, auf Arabisch, Japanisch und Chinesisch 300. Teile längere Texte an einem Absatz.

## Wenn etwas nicht klappt

| Meldung | Was zu tun ist |
|---|---|
| `ACCESS NEEDED` | Akzeptiere die Bedingungen auf der Modellseite und führe dann `hf auth login` aus. |
| `NO CONNECTION` | Prüfe die Internetverbindung und versuche es noch einmal. Ein abgebrochener Download wird fortgesetzt. |
| `out of memory` | Schließe andere große Programme und versuche es noch einmal. |
| `command not found: mertvox` | Schalte die Umgebung ein: `source .venv/bin/activate` |
| `the end may be broken` | Diese Aufnahme ist viel länger als die anderen. Mach mit `/again` neue. |

## Gut zu wissen

Die Qualität schwankt von Aufnahme zu Aufnahme und erreicht nicht die besten kommerziellen Stimmen. Die türkischen Stimmen hat eine einzelne Person bewertet. Die anderen Sprachen hat noch niemand mit dieser Muttersprache bewertet.

Die Stimme wird von KI erzeugt: Sag das deinen Zuhörern und ahme keine echte Person ohne Erlaubnis nach.

Quellen und Lizenz: [NOTICE](../NOTICE) · [LICENSE](../LICENSE)
