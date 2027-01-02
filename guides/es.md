# Guía de MertVox

[English](en.md) · [Türkçe](tr.md) · [Español](es.md) · [Português](pt.md) · [Deutsch](de.md) · [Français](fr.md) · [Italiano](it.md) · [Русский](ru.md) · [العربية](ar.md) · [日本語](ja.md) · [中文](zh.md) · [Bahasa Indonesia](id.md)

MertVox lee cuentos cortos en voz alta como los contaría una persona, en 12 idiomas. Todo funciona en tu propio ordenador y es gratis.

## Qué necesitas

|  |  |
|---|---|
| Ordenador | Un Mac con chip de Apple (probado, 24 GB de memoria) o un PC con Windows o Linux, mejor con tarjeta NVIDIA (debería funcionar, aún sin probar con la voz real) |
| Espacio | Unos 10 GB en el disco. El modelo de voz (5,2 GB) se descarga una sola vez |
| Cuenta | Una cuenta gratuita de Hugging Face |

## Instalación

1. Abre el terminal. **Mac:** pulsa ⌘ y espacio, escribe `Terminal` y pulsa Intro. **Windows:** pulsa la tecla Windows, escribe `PowerShell` y pulsa Intro. **Linux:** pulsa Ctrl, Alt y T.
2. Copia en él la línea para tu ordenador y pulsa Intro:

**macOS, Linux**

```bash
curl -fsSL https://raw.githubusercontent.com/mertturedu/mertvox/main/install.sh | sh
```

**Windows**

```powershell
irm https://raw.githubusercontent.com/mertturedu/mertvox/main/install.ps1 | iex
```

Tarda unos minutos. Trae su propio Python y el PyTorch adecuado para tu tarjeta gráfica, y no necesita permisos de administrador. [Otras formas de instalarlo](../README.md#other-ways-to-install) (página en inglés).

3. Abre una ventana **nueva** del terminal y escribe:

```bash
mertvox
```

## El primer inicio

MertVox te guía en tres pasos. Solo se hace una vez:

1. **Inicia sesión** en Hugging Face con tu navegador. La cuenta es gratuita.
2. **Acepta las condiciones** en la página que se abre: pulsa "Agree and access repository".
3. **Descarga** el modelo de voz. Una barra muestra cuánto falta. Puedes parar con Ctrl-C; `mertvox setup` continúa más tarde.

![El inicio de MertVox en el terminal](../docs/studio-start.png)

## El estudio

Escribe un texto y pulsa Intro. MertVox lo lee tres veces y reproduce la primera toma. Cada toma suena distinta: escucha y quédate con la mejor. Una barra muestra el progreso de cada toma. Después, cada toma aparece como una onda de sonido con su duración, y se ven las pausas.

![Tres tomas con su progreso y sus ondas de sonido](../docs/studio-reading.png)

| Tecla | Qué hace |
|---|---|
| `/` | abre el menú de comandos: elige con ↑ ↓ e Intro |
| `↑` | recupera un texto anterior |
| `Space` | reproduce una voz en la lista de `/voice` |
| `Ctrl-C` | para una lectura; dos veces: cierra el estudio |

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
| `/setup` | trae el modelo de voz: sesión, condiciones, descarga |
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
| `zelya` | inglés, mujer joven de voz clara y rápida |
| `nerisa` | inglés, mujer de voz tranquila y nítida |
| `velmira` | inglés, mujer de voz uniforme y acento británico |
| `corvan` | inglés, hombre de voz grave y firme |
| `kaelor` | inglés, hombre de voz suave y cálida |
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
| `ACCESS NEEDED` | Escribe `/setup` en el estudio o ejecuta `mertvox setup`. |
| `NO CONNECTION` | Comprueba la conexión a internet e inténtalo de nuevo. Una descarga interrumpida continúa. |
| `out of memory` | Cierra otros programas pesados e inténtalo de nuevo. |
| `command not found: mertvox` | Abre una ventana nueva del terminal. Si no ayuda, ejecuta otra vez la línea de la instalación. |
| `the end may be broken` | Esta toma es mucho más larga que las demás. Crea otras con `/again`. |
| cualquier otra cosa | Ejecuta `mertvox doctor`: encuentra el problema y dice cómo resolverlo. |

## Actualizar y eliminar

Para actualizar, ejecuta otra vez la línea de la instalación. Para eliminar MertVox:

```bash
uv tool uninstall mertvox
```

El modelo de voz está en la carpeta `~/.cache/huggingface`. Borra la carpeta `models--mertturedu--mertvox` dentro de `hub` para recuperar el espacio.

## Conviene saber

La calidad cambia de una toma a otra y no alcanza la de las mejores voces comerciales. Las voces turcas las evaluó un solo oyente. Ningún hablante nativo ha evaluado aún los demás idiomas.

La voz está hecha con IA: díselo a tus oyentes y no imites a una persona real sin permiso.

Fuentes y licencia: [NOTICE](../NOTICE) · [LICENSE](../LICENSE)
