# Guida di MertVox

[English](en.md) · [Türkçe](tr.md) · [Español](es.md) · [Português](pt.md) · [Deutsch](de.md) · [Français](fr.md) · [Italiano](it.md) · [Русский](ru.md) · [العربية](ar.md) · [日本語](ja.md) · [中文](zh.md) · [Bahasa Indonesia](id.md)

MertVox legge ad alta voce brevi storie come le racconterebbe una persona, in 12 lingue. Tutto funziona gratis sul tuo computer.

## Che cosa ti serve

|  |  |
|---|---|
| Computer | Mac con Apple Silicon, provato con 24 GB di memoria. Le schede grafiche NVIDIA dovrebbero funzionare, ma non sono ancora state provate. |
| Python | Versione 3.10, 3.11 o 3.12 |
| Download | Circa 5,7 GB, una volta sola |
| Account | Un account Hugging Face gratuito |

## Installazione

1. Apri la [pagina del modello](https://huggingface.co/mertturedu/mertvox), accedi e accetta le condizioni. Si fa una volta sola.
2. Poi copia queste righe nel terminale:

```bash
git clone https://github.com/mertturedu/mertvox && cd mertvox
python3.12 -m venv .venv && source .venv/bin/activate
pip install -e .
hf auth login
mertvox check
```

**Windows o Linux?** Usa i [comandi per il tuo sistema](../README.md#install) (pagina in inglese). Se qualcosa non funziona, esegui `mertvox doctor`.

`mertvox check` scarica il modello, fa una lettura di prova e mostra `OK`.

In ogni nuova finestra del terminale, entra prima nella cartella e attiva l'ambiente:

```bash
cd mertvox && source .venv/bin/activate
```

## Lo studio

Aprilo con questo comando:

```bash
mertvox
```

Scrivi un testo e premi Invio. MertVox lo legge tre volte e riproduce la prima lettura. Ogni lettura è diversa: ascolta e tieni la migliore.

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
| `denvar` | turco, voce maschile più giovane e brillante; queste quattro voci sono nuove nella versione 0.6.0 |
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
| `ACCESS NEEDED` | Accetta le condizioni nella pagina del modello, poi esegui `hf auth login`. |
| `NO CONNECTION` | Controlla la connessione a internet e riprova. Un download interrotto riprende. |
| `out of memory` | Chiudi gli altri programmi pesanti e riprova. |
| `command not found: mertvox` | Attiva l'ambiente: `source .venv/bin/activate` |
| `the end may be broken` | Questa lettura è molto più lunga delle altre. Creane di nuove con `/again`. |

## Buono a sapersi

La qualità cambia da una lettura all'altra e non è al livello delle migliori voci commerciali. Le voci turche sono state valutate da un solo ascoltatore. Nessun madrelingua ha ancora valutato le altre lingue.

La voce è creata dall'IA: dillo a chi ascolta e non imitare una persona reale senza permesso.

Fonti e licenza: [NOTICE](../NOTICE) · [LICENSE](../LICENSE)
