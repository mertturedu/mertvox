# Guia do MertVox

[English](en.md) · [Türkçe](tr.md) · [Español](es.md) · [Português](pt.md) · [Deutsch](de.md) · [Français](fr.md) · [Italiano](it.md) · [Русский](ru.md) · [العربية](ar.md) · [日本語](ja.md) · [中文](zh.md) · [Bahasa Indonesia](id.md)

O MertVox lê histórias curtas em voz alta como uma pessoa contaria, em 12 idiomas. Tudo roda no seu próprio computador, de graça.

## Do que você precisa

|  |  |
|---|---|
| Computador | Mac com Apple Silicon, testado com 24 GB de memória. Placas NVIDIA devem funcionar, mas ainda não foram testadas. |
| Python | Versão 3.10, 3.11 ou 3.12 |
| Download | Cerca de 5,7 GB, só uma vez |
| Conta | Uma conta gratuita no Hugging Face |

## Instalação

1. Abra a [página do modelo](https://huggingface.co/mertturedu/mertvox), entre na sua conta e aceite as condições. Isso é feito só uma vez.
2. Depois copie estas linhas no terminal:

```bash
git clone https://github.com/mertturedu/mertvox && cd mertvox
python3.12 -m venv .venv && source .venv/bin/activate
pip install -e .
hf auth login
mertvox check
```

**Windows ou Linux?** Use os [comandos para o seu sistema](../README.md#install) (página em inglês). Se algo não funcionar, execute `mertvox doctor`.

`mertvox check` baixa o modelo, faz uma leitura de teste e mostra `OK`.

Em cada nova janela do terminal, primeiro entre na pasta e ative o ambiente:

```bash
cd mertvox && source .venv/bin/activate
```

## O estúdio

Abra com este comando:

```bash
mertvox
```

Escreva um texto e pressione Enter. O MertVox lê três vezes e toca a primeira leitura. Cada leitura soa diferente: ouça e fique com a melhor.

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
| `denvar` | turco, homem mais jovem, de voz brilhante; estas quatro vozes são novas na versão 0.6.0 |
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
| `ACCESS NEEDED` | Aceite as condições na página do modelo e execute `hf auth login`. |
| `NO CONNECTION` | Verifique a internet e tente de novo. Um download interrompido continua de onde parou. |
| `out of memory` | Feche outros programas pesados e tente de novo. |
| `command not found: mertvox` | Ative o ambiente: `source .venv/bin/activate` |
| `the end may be broken` | Esta leitura é muito mais longa que as outras. Crie novas com `/again`. |

## Bom saber

A qualidade muda de uma leitura para outra e não chega ao nível das melhores vozes comerciais. As vozes turcas foram avaliadas por um ouvinte. Nenhum falante nativo avaliou os outros idiomas ainda.

A voz é feita por IA: avise quem ouve e não imite uma pessoa real sem permissão.

Fontes e licença: [NOTICE](../NOTICE) · [LICENSE](../LICENSE)
