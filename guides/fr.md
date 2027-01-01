# Guide de MertVox

[English](en.md) · [Türkçe](tr.md) · [Español](es.md) · [Português](pt.md) · [Deutsch](de.md) · [Français](fr.md) · [Italiano](it.md) · [Русский](ru.md) · [العربية](ar.md) · [日本語](ja.md) · [中文](zh.md) · [Bahasa Indonesia](id.md)

MertVox lit de courtes histoires à voix haute, comme une personne les raconterait, en 12 langues. Tout fonctionne gratuitement sur votre propre ordinateur.

## Ce qu'il vous faut

|  |  |
|---|---|
| Ordinateur | Mac avec Apple Silicon, testé avec 24 Go de mémoire. Les cartes graphiques NVIDIA devraient fonctionner, mais n'ont pas encore été testées. |
| Python | Version 3.10, 3.11 ou 3.12 |
| Téléchargement | Environ 5,7 Go, une seule fois |
| Compte | Un compte Hugging Face gratuit |

## Installation

1. Ouvrez la [page du modèle](https://huggingface.co/mertturedu/mertvox), connectez-vous et acceptez les conditions. C'est à faire une seule fois.
2. Copiez ensuite ces lignes dans le terminal :

```bash
git clone https://github.com/mertturedu/mertvox && cd mertvox
python3.12 -m venv .venv && source .venv/bin/activate
pip install -e .
hf auth login
mertvox check
```

**Windows ou Linux ?** Utilisez les [commandes pour votre système](../README.md#install) (page en anglais). Si quelque chose ne marche pas, lancez `mertvox doctor`.

`mertvox check` télécharge le modèle, fait une lecture d'essai et affiche `OK`.

Dans chaque nouvelle fenêtre du terminal, allez d'abord dans le dossier et activez l'environnement :

```bash
cd mertvox && source .venv/bin/activate
```

## Le studio

Ouvrez-le avec cette commande :

```bash
mertvox
```

Écrivez un texte et appuyez sur Entrée. MertVox le lit trois fois et joue la première prise. Chaque prise est différente : écoutez et gardez la meilleure.

Les commandes commencent par `/` :

| Commande | Ce qu'elle fait |
|---|---|
| `/help` | affiche toutes les commandes |
| `/lang` | choisit la langue : `/lang es` |
| `/voice` | affiche les voix et en choisit une : `/voice 2` ou `/voice joy` |
| `/hear` | fait entendre une voix avant de l'utiliser : `/hear joy` |
| `/takes` | règle le nombre de prises : `/takes 6` |
| `/again` | relit le dernier texte et crée de nouvelles prises |
| `/play` | joue une prise : `/play 2` |
| `/stop` | arrête le son |
| `/open` | ouvre le dossier des fichiers wav |
| `/file` | lit un fichier texte : `/file story.txt` |
| `/set` | affiche et modifie tous les réglages |
| `/clear` | efface l'écran |
| `/quit` | ferme le studio |

## Voix

| Voix | Style |
|---|---|
| `narrator` | turc, narration triste et proche |
| `chat` | turc, détendue, comme avec un ami |
| `joy` | turc, joyeuse |
| `varen` | turc, voix d’homme grave et claire |
| `orvan` | turc, voix d’homme nette et régulière |
| `savrin` | turc, voix d’homme chaleureuse et vivante |
| `denvar` | turc, voix d’homme plus jeune et claire ; ces quatre voix sont nouvelles dans la version 0.6.0 |
| `en` `es` `pt` `de` `fr` `it` `ru` `ar` `ja` `zh` `id` | la façon de parler d'un lecteur natif ; choisie automatiquement selon la langue |
| `en-sad` `es-sad` `pt-sad` `de-sad` `fr-sad` `it-sad` `ru-sad` `ar-sad` `ja-sad` `zh-sad` `id-sad` | triste, pour les histoires calmes ; nouvelle et encore un peu sourde |
| `donor` | un simple enregistrement en anglais, utilisé pour toutes les autres langues |

Vous pouvez aussi utiliser un enregistrement propre de 5 à 15 secondes : `/voice my-recording.wav`. N'utilisez que des voix pour lesquelles vous avez une autorisation.

## Sans le studio

Une seule commande fait les mêmes lectures, par exemple depuis vos propres programmes :

```bash
mertvox say "Demain matin, on part tôt, et il va faire beau." --lang fr --takes 3
```

Les fichiers wav se trouvent dans le dossier `output`.

## Conseils

- Écrivez comme on parle : phrases courtes et ponctuation normale.
- Choisissez une voix qui convient à l'émotion du texte. C'est ce qui change le plus le résultat.
- Faites 6 prises d'un texte important et écartez celles dont les pauses sont étranges.
- Un texte peut avoir 600 caractères, ou 300 en arabe, en japonais et en chinois. Coupez les textes plus longs à un paragraphe.

## En cas de problème

| Message | Que faire |
|---|---|
| `ACCESS NEEDED` | Acceptez les conditions sur la page du modèle, puis lancez `hf auth login`. |
| `NO CONNECTION` | Vérifiez la connexion internet et réessayez. Un téléchargement interrompu reprend. |
| `out of memory` | Fermez les autres programmes gourmands et réessayez. |
| `command not found: mertvox` | Activez l'environnement : `source .venv/bin/activate` |
| `the end may be broken` | Cette prise est bien plus longue que les autres. Faites-en de nouvelles avec `/again`. |

## Bon à savoir

La qualité varie d'une prise à l'autre et n'atteint pas celle des meilleures voix commerciales. Les voix turques ont été évaluées par une seule personne. Aucun locuteur natif n'a encore évalué les autres langues.

La voix est produite par une IA : dites-le à vos auditeurs et n'imitez pas une personne réelle sans autorisation.

Sources et licence: [NOTICE](../NOTICE) · [LICENSE](../LICENSE)
