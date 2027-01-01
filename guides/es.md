# Guía de MertVox

[English](en.md) · [Türkçe](tr.md) · [Español](es.md) · [Português](pt.md) · [Deutsch](de.md) · [Français](fr.md) · [Italiano](it.md) · [Русский](ru.md) · [العربية](ar.md) · [日本語](ja.md) · [中文](zh.md) · [Bahasa Indonesia](id.md)

MertVox lee cuentos cortos en voz alta como los contaría una persona, en 12 idiomas. Todo funciona en tu propio ordenador y es gratis.

## Qué necesitas

|  |  |
|---|---|
| Ordenador | Mac con Apple Silicon, probado con 24 GB de memoria. Las tarjetas NVIDIA deberían funcionar, pero aún no se han probado. |
| Python | Versión 3.10, 3.11 o 3.12 |
| Descarga | Unos 5,7 GB, solo una vez |
| Cuenta | Una cuenta gratuita de Hugging Face |

## Instalación

1. Abre la [página del modelo](https://huggingface.co/mertturedu/mertvox), inicia sesión y acepta las condiciones. Solo se hace una vez.
2. Después copia estas líneas en el terminal:

```bash
git clone https://github.com/mertturedu/mertvox && cd mertvox
python3.12 -m venv .venv && source .venv/bin/activate
pip install -e .
hf auth login
mertvox check
```

**¿Windows o Linux?** Usa los [comandos para tu sistema](../README.md#install) (página en inglés). Si algo no funciona, ejecuta `mertvox doctor`.

`mertvox check` descarga el modelo, hace una lectura de prueba y muestra `OK`.

En cada ventana nueva del terminal, entra primero en la carpeta y activa el entorno:

```bash
cd mertvox && source .venv/bin/activate
```

## El estudio

Ábrelo con este comando:

```bash
mertvox
```

Escribe un texto y pulsa Intro. MertVox lo lee tres veces y reproduce la primera toma. Cada toma suena distinta: escucha y quédate con la mejor.

Los comandos empiezan por `/`:

| Comando | Qué hace |
|---|---|
| `/help` | muestra todos los comandos |
| `/lang` | elige el idioma: `/lang es` |
| `/voice` | muestra las voces y elige una: `/voice 2` o `/voice joy` |
| `/hear` | reproduce una voz antes de usarla: `/hear joy` |
| `/takes` | fija el número de tomas: `/takes 6` |
| `/again` | vuelve a leer el último texto y crea tomas nuevas |
| `/play` | reproduce una toma: `/play 2` |
| `/stop` | detiene el sonido |
| `/open` | abre la carpeta con los archivos wav |
| `/file` | lee un archivo de texto: `/file story.txt` |
| `/set` | muestra y cambia todos los ajustes |
| `/clear` | limpia la pantalla |
| `/quit` | cierra el estudio |

## Voces

| Voz | Estilo |
|---|---|
| `narrator` | turco, narración triste y cercana |
| `chat` | turco, relajada, como hablando con un amigo |
| `joy` | turco, alegre |
| `varen` | turco, hombre de voz grave y clara |
| `orvan` | turco, hombre de voz limpia y serena |
| `savrin` | turco, hombre de voz cálida y animada |
| `denvar` | turco, hombre más joven, de voz brillante; estas cuatro voces son nuevas en la versión 0.6.0 |
| `en` `es` `pt` `de` `fr` `it` `ru` `ar` `ja` `zh` `id` | la forma de hablar de un lector nativo; se elige automáticamente según el idioma |
| `en-sad` `es-sad` `pt-sad` `de-sad` `fr-sad` `it-sad` `ru-sad` `ar-sad` `ja-sad` `zh-sad` `id-sad` | triste, para historias tranquilas; nueva y todavía algo apagada |
| `donor` | una grabación sencilla en inglés, para todos los demás idiomas |

También puedes usar una grabación limpia de 5 a 15 segundos: `/voice my-recording.wav`. Usa solo voces para las que tengas permiso.

## Sin el estudio

Un solo comando hace las mismas lecturas, por ejemplo desde tus propios programas:

```bash
mertvox say "Todavía tengo guardado el número de mi abuela." --lang es --takes 3
```

Los archivos wav están en la carpeta `output`.

## Consejos

- Escribe como se habla: frases cortas y puntuación normal.
- Elige una voz que encaje con la emoción del texto. Es lo que más cambia el resultado.
- Haz 6 tomas de un texto importante y descarta las que tengan pausas raras.
- Un texto puede tener 600 caracteres, o 300 en árabe, japonés y chino. Divide los textos más largos por párrafos.

## Si algo falla

| Mensaje | Qué hacer |
|---|---|
| `ACCESS NEEDED` | Acepta las condiciones en la página del modelo y ejecuta `hf auth login`. |
| `NO CONNECTION` | Comprueba la conexión a internet e inténtalo de nuevo. Una descarga interrumpida continúa. |
| `out of memory` | Cierra otros programas pesados e inténtalo de nuevo. |
| `command not found: mertvox` | Activa el entorno: `source .venv/bin/activate` |
| `the end may be broken` | Esta toma es mucho más larga que las demás. Crea otras con `/again`. |

## Conviene saber

La calidad cambia de una toma a otra y no alcanza la de las mejores voces comerciales. Las voces turcas las evaluó un solo oyente. Ningún hablante nativo ha evaluado aún los demás idiomas.

La voz está hecha con IA: díselo a tus oyentes y no imites a una persona real sin permiso.

Fuentes y licencia: [NOTICE](../NOTICE) · [LICENSE](../LICENSE)
