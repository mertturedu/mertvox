# Guida di MertVox

[English](en.md) · [Türkçe](tr.md) · [Español](es.md) · [Português](pt.md) · [Deutsch](de.md) · [Français](fr.md) · [Italiano](it.md) · [Русский](ru.md) · [العربية](ar.md) · [日本語](ja.md) · [中文](zh.md) · [Bahasa Indonesia](id.md)

MertVox legge ad alta voce brevi storie come le racconterebbe una persona, in 12 lingue. Tutto funziona gratis sul tuo computer.

## Che cosa ti serve

|  |  |
|---|---|
| Computer | Un Mac con chip Apple (provato, 24 GB di memoria) o un PC con Windows o Linux, meglio con una scheda NVIDIA (dovrebbe funzionare, non ancora provato con la voce vera) |
| Spazio | Circa 10 GB sul disco. Il modello vocale (5,2 GB) si scarica una volta sola |
| Account | Un account Hugging Face gratuito |

## Installazione

1. Apri il terminale. **Mac:** premi ⌘ e spazio, scrivi `Terminal`, premi Invio. **Windows:** premi il tasto Windows, scrivi `PowerShell`, premi Invio. **Linux:** premi Ctrl, Alt e T.
2. Copiaci dentro la riga per il tuo computer e premi Invio:

**macOS, Linux**

```bash
curl -fsSL https://raw.githubusercontent.com/mertturedu/mertvox/main/install.sh | sh
```

**Windows**

```powershell
irm https://raw.githubusercontent.com/mertturedu/mertvox/main/install.ps1 | iex
```

Ci vuole qualche minuto. Porta con sé il proprio Python e il PyTorch adatto alla tua scheda grafica, e non servono diritti di amministratore. [Altri modi di installare](../README.md#other-ways-to-install) (pagina in inglese).

3. Apri una **nuova** finestra del terminale e scrivi:

```bash
mertvox
```

## Il primo avvio

MertVox ti guida in tre passi. Lo fai una volta sola:

1. **Accedi** a Hugging Face con il browser. L'account è gratuito.
2. **Accetta le condizioni** nella pagina che si apre: premi "Agree and access repository".
3. **Scarica** il modello vocale. Una barra mostra quanto manca. Puoi fermarti con Ctrl-C; `mertvox setup` riprende più tardi.

![L'avvio di MertVox nel terminale](../docs/studio-start.png)

## Lo studio

Scrivi un testo e premi Invio. MertVox lo legge tre volte e riproduce la prima lettura. Ogni lettura è diversa: ascolta e tieni la migliore. Una barra mostra i progressi di ogni ripresa. Poi ogni ripresa appare come un'onda sonora con la sua durata, e si vedono le pause.

![Tre riprese con i loro progressi e le onde sonore](../docs/studio-reading.png)

| Tasto | Che cosa fa |
|---|---|
| `/` | apre il menu dei comandi: scegli con ↑ ↓ e Invio |
| `↑` | richiama un testo precedente |
| `Space` | fa sentire una voce nell'elenco di `/voice` |
| `Ctrl-C` | ferma una lettura; due volte: chiude lo studio |

I comandi iniziano con `/`:

| Comando | Che cosa fa |
|---|---|
| `/help` | mostra tutti i comandi |
| `/lang` | sceglie la lingua: `/lang es` |
| `/voice` | mostra le voci e ne sceglie una: `/voice 2` oppure `/voice joy` |
| `/hear` | fa sentire una voce prima di usarla: `/hear joy` |
| `/takes` | imposta il numero di letture: `/takes 6` |
| `/again` | rilegge l'ultimo testo e crea nuove letture |
| `/play` | riproduce una lettura: `/play 2` |
| `/stop` | ferma l'audio |
| `/open` | apre la cartella con i file wav |
| `/file` | legge un file di testo: `/file story.txt` |
| `/set` | mostra e cambia tutte le impostazioni |
| `/setup` | porta il modello vocale: accesso, condizioni, download |
| `/clear` | pulisce lo schermo |
| `/quit` | chiude lo studio |

## Voci

| Voce | Stile |
|---|---|
| `narrator` | turco, narrazione triste e vicina |
| `chat` | turco, rilassata, come tra amici |
| `joy` | turco, allegra |
| `varen` | turco, voce maschile profonda e chiara |
| `orvan` | turco, voce maschile pulita ed equilibrata |
| `savrin` | turco, voce maschile calda e vivace |
| `zelya` | inglese, voce femminile giovane, chiara e svelta |
| `nerisa` | inglese, voce femminile calma e nitida |
| `velmira` | inglese, voce femminile uniforme, con accento britannico |
| `corvan` | inglese, voce maschile profonda e decisa |
| `kaelor` | inglese, voce maschile morbida e calda |
| `en` `es` `pt` `de` `fr` `it` `ru` `ar` `ja` `zh` `id` | il modo di parlare di un lettore madrelingua; scelta automaticamente in base alla lingua |
| `en-sad` `es-sad` `pt-sad` `de-sad` `fr-sad` `it-sad` `ru-sad` `ar-sad` `ja-sad` `zh-sad` `id-sad` | triste, per storie tranquille; nuova e ancora un po' spenta |
| `donor` | una semplice registrazione in inglese, usata per tutte le altre lingue |

Puoi usare anche una registrazione pulita di 5-15 secondi: `/voice my-recording.wav`. Usa solo voci per cui hai il permesso.

## Senza lo studio

Un solo comando fa le stesse letture, per esempio dai tuoi programmi:

```bash
mertvox say "Domani mattina partiamo presto, e il tempo sembra bello." --lang it --takes 3
```

I file wav si trovano nella cartella `output`.

## Consigli

- Scrivi come si parla: frasi brevi e punteggiatura normale.
- Scegli una voce adatta all'emozione del testo. È ciò che cambia di più il risultato.
- Fai 6 letture di un testo importante e scarta quelle con pause strane.
- Un testo può avere 600 caratteri, o 300 in arabo, giapponese e cinese. Dividi i testi più lunghi tra un paragrafo e l'altro.

## Se qualcosa non va

| Messaggio | Che cosa fare |
|---|---|
| `ACCESS NEEDED` | Scrivi `/setup` nello studio o esegui `mertvox setup`. |
| `NO CONNECTION` | Controlla la connessione a internet e riprova. Un download interrotto riprende. |
| `out of memory` | Chiudi gli altri programmi pesanti e riprova. |
| `command not found: mertvox` | Apri una nuova finestra del terminale. Se non aiuta, esegui di nuovo la riga dell'installazione. |
| `the end may be broken` | Questa lettura è molto più lunga delle altre. Creane di nuove con `/again`. |
| qualsiasi altra cosa | Esegui `mertvox doctor`: trova il problema e dice come risolverlo. |

## Aggiornare e rimuovere

Per aggiornare, esegui di nuovo la riga dell'installazione. Per rimuovere MertVox:

```bash
uv tool uninstall mertvox
```

Il modello vocale è nella cartella `~/.cache/huggingface`. Cancella la cartella `models--mertturedu--mertvox` in `hub` per recuperare lo spazio.

## Buono a sapersi

La qualità cambia da una lettura all'altra e non è al livello delle migliori voci commerciali. Le voci turche sono state valutate da un solo ascoltatore. Nessun madrelingua ha ancora valutato le altre lingue.

La voce è creata dall'IA: dillo a chi ascolta e non imitare una persona reale senza permesso.

Fonti e licenza: [NOTICE](../NOTICE) · [LICENSE](../LICENSE)
