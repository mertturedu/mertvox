# Guia do MertVox

[English](en.md) · [Türkçe](tr.md) · [Español](es.md) · [Português](pt.md) · [Deutsch](de.md) · [Français](fr.md) · [Italiano](it.md) · [Русский](ru.md) · [العربية](ar.md) · [日本語](ja.md) · [中文](zh.md) · [Bahasa Indonesia](id.md)

O MertVox lê histórias curtas em voz alta como uma pessoa contaria, em 12 idiomas. Tudo roda no seu próprio computador, de graça.

## Do que você precisa

|  |  |
|---|---|
| Computador | Um Mac com chip da Apple (testado, 24 GB de memória) ou um PC com Windows ou Linux, de preferência com placa NVIDIA (deve funcionar, ainda não testado com a voz real) |
| Espaço | Cerca de 10 GB no disco. O modelo de voz (5,2 GB) é baixado uma única vez |
| Conta | Uma conta gratuita no Hugging Face |

## Instalação

1. Abra o terminal. **Mac:** pressione ⌘ e espaço, digite `Terminal` e pressione Enter. **Windows:** pressione a tecla Windows, digite `PowerShell` e pressione Enter. **Linux:** pressione Ctrl, Alt e T.
2. Copie para ele a linha do seu computador e pressione Enter:

**macOS, Linux**

```bash
curl -fsSL https://raw.githubusercontent.com/mertturedu/mertvox/main/install.sh | sh
```

**Windows**

```powershell
irm https://raw.githubusercontent.com/mertturedu/mertvox/main/install.ps1 | iex
```

Leva alguns minutos. Traz o próprio Python e o PyTorch certo para a sua placa de vídeo, e não precisa de permissão de administrador. [Outras formas de instalar](../README.md#other-ways-to-install) (página em inglês).

3. Abra uma janela **nova** do terminal e digite:

```bash
mertvox
```

## O primeiro início

O MertVox guia você em três passos. Isso é feito só uma vez:

1. **Entre** no Hugging Face pelo navegador. A conta é gratuita.
2. **Aceite as condições** na página que se abre: clique em "Agree and access repository".
3. **Baixe** o modelo de voz. Uma barra mostra quanto falta. Você pode parar com Ctrl-C; `mertvox setup` continua depois.

![O início do MertVox no terminal](../docs/studio-start.png)

## O estúdio

Escreva um texto e pressione Enter. O MertVox lê três vezes e toca a primeira leitura. Cada leitura soa diferente: ouça e fique com a melhor. Uma barra mostra o progresso de cada tomada. Depois, cada tomada aparece como uma onda sonora com a sua duração, e dá para ver as pausas.

![Três tomadas com o progresso e as ondas sonoras](../docs/studio-reading.png)

| Tecla | O que faz |
|---|---|
| `/` | abre o menu de comandos: escolha com ↑ ↓ e Enter |
| `↑` | traz de volta um texto anterior |
| `Space` | toca uma voz na lista de `/voice` |
| `Ctrl-C` | para uma leitura; duas vezes: fecha o estúdio |

Os comandos começam com `/`:

| Comando | O que faz |
|---|---|
| `/help` | mostra todos os comandos |
| `/lang` | escolhe o idioma: `/lang es` |
| `/voice` | mostra as vozes e escolhe uma: `/voice 2` ou `/voice joy` |
| `/hear` | toca uma voz antes de você usá-la: `/hear joy` |
| `/takes` | define o número de leituras: `/takes 6` |
| `/again` | lê o último texto de novo e cria novas leituras |
| `/play` | toca uma leitura: `/play 2` |
| `/stop` | para o som |
| `/open` | abre a pasta com os arquivos wav |
| `/file` | lê um arquivo de texto: `/file story.txt` |
| `/set` | mostra e altera todas as configurações |
| `/setup` | traz o modelo de voz: login, condições, download |
| `/clear` | limpa a tela |
| `/quit` | fecha o estúdio |

## Vozes

| Voz | Estilo |
|---|---|
| `narrator` | turco, narração triste e próxima |
| `chat` | turco, descontraída, como numa conversa com um amigo |
| `joy` | turco, alegre |
| `varen` | turco, homem de voz grave e clara |
| `orvan` | turco, homem de voz limpa e equilibrada |
| `savrin` | turco, homem de voz calorosa e animada |
| `zelya` | inglês, mulher jovem de voz clara e rápida |
| `nerisa` | inglês, mulher de voz calma e nítida |
| `velmira` | inglês, mulher de voz uniforme e sotaque britânico |
| `corvan` | inglês, homem de voz grave e firme |
| `kaelor` | inglês, homem de voz suave e calorosa |
| `en` `es` `pt` `de` `fr` `it` `ru` `ar` `ja` `zh` `id` | o jeito de falar de um leitor nativo; escolhida automaticamente conforme o idioma |
| `en-sad` `es-sad` `pt-sad` `de-sad` `fr-sad` `it-sad` `ru-sad` `ar-sad` `ja-sad` `zh-sad` `id-sad` | triste, para histórias calmas; nova e ainda um pouco abafada |
| `donor` | uma gravação simples em inglês, usada em todos os outros idiomas |

Você também pode usar uma gravação limpa de 5 a 15 segundos: `/voice my-recording.wav`. Use apenas vozes para as quais você tem permissão.

## Sem o estúdio

Um único comando faz as mesmas leituras, por exemplo a partir dos seus programas:

```bash
mertvox say "Eu ainda tenho o número da minha avó salvo no celular." --lang pt --takes 3
```

Os arquivos wav ficam na pasta `output`.

## Dicas

- Escreva como se fala: frases curtas e pontuação normal.
- Escolha uma voz que combine com o sentimento do texto. É o que mais muda o resultado.
- Faça 6 leituras de um texto importante e descarte as que tiverem pausas estranhas.
- Um texto pode ter 600 caracteres, ou 300 em árabe, japonês e chinês. Divida textos maiores por parágrafo.

## Se algo der errado

| Mensagem | O que fazer |
|---|---|
| `ACCESS NEEDED` | Digite `/setup` no estúdio ou execute `mertvox setup`. |
| `NO CONNECTION` | Verifique a internet e tente de novo. Um download interrompido continua de onde parou. |
| `out of memory` | Feche outros programas pesados e tente de novo. |
| `command not found: mertvox` | Abra uma janela nova do terminal. Se não ajudar, execute de novo a linha da instalação. |
| `the end may be broken` | Esta leitura é muito mais longa que as outras. Crie novas com `/again`. |
| qualquer outra coisa | Execute `mertvox doctor`: ele encontra o problema e diz como resolver. |

## Atualizar e remover

Para atualizar, execute de novo a linha da instalação. Para remover o MertVox:

```bash
uv tool uninstall mertvox
```

O modelo de voz fica na pasta `~/.cache/huggingface`. Apague a pasta `models--mertturedu--mertvox` dentro de `hub` para recuperar o espaço.

## Bom saber

A qualidade muda de uma leitura para outra e não chega ao nível das melhores vozes comerciais. As vozes turcas foram avaliadas por um ouvinte. Nenhum falante nativo avaliou os outros idiomas ainda.

A voz é feita por IA: avise quem ouve e não imite uma pessoa real sem permissão.

Fontes e licença: [NOTICE](../NOTICE) · [LICENSE](../LICENSE)
