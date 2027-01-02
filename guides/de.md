# MertVox-Anleitung

[English](en.md) · [Türkçe](tr.md) · [Español](es.md) · [Português](pt.md) · [Deutsch](de.md) · [Français](fr.md) · [Italiano](it.md) · [Русский](ru.md) · [العربية](ar.md) · [日本語](ja.md) · [中文](zh.md) · [Bahasa Indonesia](id.md)

MertVox liest kurze Geschichten so vor, wie ein Mensch sie erzählt, in 12 Sprachen. Alles läuft kostenlos auf deinem eigenen Computer.

## Was du brauchst

|  |  |
|---|---|
| Computer | Ein Mac mit Apple-Chip (getestet, 24 GB Arbeitsspeicher) oder ein PC mit Windows oder Linux, am besten mit NVIDIA-Karte (sollte laufen, mit der echten Stimme noch nicht getestet) |
| Platz | Etwa 10 GB auf der Festplatte. Das Sprachmodell (5,2 GB) wird nur einmal geladen |
| Konto | Ein kostenloses Hugging-Face-Konto |

## Installation

1. Öffne das Terminal. **Mac:** Drücke ⌘ und Leertaste, tippe `Terminal`, drücke Enter. **Windows:** Drücke die Windows-Taste, tippe `PowerShell`, drücke Enter. **Linux:** Drücke Strg, Alt und T.
2. Kopiere die Zeile für deinen Computer hinein und drücke Enter:

**macOS, Linux**

```bash
curl -fsSL https://raw.githubusercontent.com/mertturedu/mertvox/main/install.sh | sh
```

**Windows**

```powershell
irm https://raw.githubusercontent.com/mertturedu/mertvox/main/install.ps1 | iex
```

Das dauert ein paar Minuten. Es bringt ein eigenes Python und das passende PyTorch für deine Grafikkarte mit und braucht keine Administratorrechte. [Andere Wege](../README.md#other-ways-to-install) (englische Seite).

3. Öffne ein **neues** Terminalfenster und tippe:

```bash
mertvox
```

## Der erste Start

MertVox führt dich durch drei Schritte. Das machst du nur einmal:

1. **Melde dich** mit dem Browser bei Hugging Face **an**. Das Konto ist kostenlos.
2. **Akzeptiere die Bedingungen** auf der Seite, die sich öffnet: Drücke "Agree and access repository".
3. **Lade** das Sprachmodell **herunter**. Ein Balken zeigt, wie viel noch fehlt. Mit Strg-C kannst du anhalten; `mertvox setup` macht später weiter.

![Der Start von MertVox im Terminal](../docs/studio-start.png)

## Das Studio

Schreib einen Text und drücke Enter. MertVox liest ihn dreimal und spielt die erste Aufnahme ab. Jede Aufnahme klingt anders: Hör sie dir an und behalte die beste. Ein Balken zeigt den Fortschritt jeder Aufnahme. Danach erscheint jede Aufnahme als Schallwelle mit ihrer Länge, und man sieht die Pausen.

![Drei Aufnahmen mit Fortschritt und Schallwellen](../docs/studio-reading.png)

| Taste | Wirkung |
|---|---|
| `/` | öffnet das Menü der Befehle: mit ↑ ↓ und Enter wählen |
| `↑` | holt einen früheren Text zurück |
| `Space` | spielt eine Stimme in der Liste von `/voice` |
| `Ctrl-C` | hält eine Lesung an; zweimal: schließt das Studio |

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
| `/setup` | holt das Sprachmodell: Anmeldung, Bedingungen, Download |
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
| `zelya` | Englisch, junge, helle und flotte Frauenstimme |
| `nerisa` | Englisch, ruhige und klare Frauenstimme |
| `velmira` | Englisch, gleichmäßige Frauenstimme mit britischem Akzent |
| `corvan` | Englisch, tiefe und feste Männerstimme |
| `kaelor` | Englisch, sanfte und warme Männerstimme |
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
| `ACCESS NEEDED` | Tippe `/setup` im Studio oder führe `mertvox setup` aus. |
| `NO CONNECTION` | Prüfe die Internetverbindung und versuche es noch einmal. Ein abgebrochener Download wird fortgesetzt. |
| `out of memory` | Schließe andere große Programme und versuche es noch einmal. |
| `command not found: mertvox` | Öffne ein neues Terminalfenster. Hilft das nicht, führe die Zeile aus der Installation noch einmal aus. |
| `the end may be broken` | Diese Aufnahme ist viel länger als die anderen. Mach mit `/again` neue. |
| alles andere | Führe `mertvox doctor` aus: Es findet das Problem und sagt, wie man es löst. |

## Aktualisieren und entfernen

Zum Aktualisieren führst du die Zeile aus der Installation noch einmal aus. So entfernst du MertVox:

```bash
uv tool uninstall mertvox
```

Das Sprachmodell liegt im Ordner `~/.cache/huggingface`. Lösche dort in `hub` den Ordner `models--mertturedu--mertvox`, um den Platz zurückzubekommen.

## Gut zu wissen

Die Qualität schwankt von Aufnahme zu Aufnahme und erreicht nicht die besten kommerziellen Stimmen. Die türkischen Stimmen hat eine einzelne Person bewertet. Die anderen Sprachen hat noch niemand mit dieser Muttersprache bewertet.

Die Stimme wird von KI erzeugt: Sag das deinen Zuhörern und ahme keine echte Person ohne Erlaubnis nach.

Quellen und Lizenz: [NOTICE](../NOTICE) · [LICENSE](../LICENSE)
