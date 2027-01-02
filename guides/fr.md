# Guide de MertVox

[English](en.md) · [Türkçe](tr.md) · [Español](es.md) · [Português](pt.md) · [Deutsch](de.md) · [Français](fr.md) · [Italiano](it.md) · [Русский](ru.md) · [العربية](ar.md) · [日本語](ja.md) · [中文](zh.md) · [Bahasa Indonesia](id.md)

MertVox lit de courtes histoires à voix haute, comme une personne les raconterait, en 12 langues. Tout fonctionne gratuitement sur votre propre ordinateur.

## Ce qu'il vous faut

|  |  |
|---|---|
| Ordinateur | Un Mac avec une puce Apple (testé, 24 Go de mémoire) ou un PC sous Windows ou Linux, de préférence avec une carte NVIDIA (devrait fonctionner, pas encore testé avec la vraie voix) |
| Place | Environ 10 Go sur le disque. Le modèle de voix (5,2 Go) n'est téléchargé qu'une fois |
| Compte | Un compte Hugging Face gratuit |

## Installation

1. Ouvrez le terminal. **Mac :** appuyez sur ⌘ et espace, tapez `Terminal`, puis Entrée. **Windows :** appuyez sur la touche Windows, tapez `PowerShell`, puis Entrée. **Linux :** appuyez sur Ctrl, Alt et T.
2. Copiez-y la ligne qui correspond à votre ordinateur et appuyez sur Entrée :

**macOS, Linux**

```bash
curl -fsSL https://raw.githubusercontent.com/mertturedu/mertvox/main/install.sh | sh
```

**Windows**

```powershell
irm https://raw.githubusercontent.com/mertturedu/mertvox/main/install.ps1 | iex
```

Cela prend quelques minutes. L'installation apporte son propre Python et le PyTorch adapté à votre carte graphique, sans droits d'administrateur. [Autres façons d'installer](../README.md#other-ways-to-install) (page en anglais).

3. Ouvrez une **nouvelle** fenêtre de terminal et tapez :

```bash
mertvox
```

## Le premier démarrage

MertVox vous guide en trois étapes. Vous ne le faites qu'une fois :

1. **Connectez-vous** à Hugging Face avec votre navigateur. Le compte est gratuit.
2. **Acceptez les conditions** sur la page qui s'ouvre : cliquez sur "Agree and access repository".
3. **Téléchargez** le modèle de voix. Une barre montre ce qui reste. Vous pouvez arrêter avec Ctrl-C ; `mertvox setup` reprend plus tard.

![Le démarrage de MertVox dans le terminal](../docs/studio-start.png)

## Le studio

Écrivez un texte et appuyez sur Entrée. MertVox le lit trois fois et joue la première prise. Chaque prise est différente : écoutez et gardez la meilleure. Une barre montre la progression de chaque prise. Ensuite, chaque prise apparaît comme une onde sonore avec sa durée, et l'on voit les pauses.

![Trois prises avec leur progression et leurs ondes sonores](../docs/studio-reading.png)

| Touche | Effet |
|---|---|
| `/` | ouvre le menu des commandes : choisissez avec ↑ ↓ et Entrée |
| `↑` | rappelle un texte précédent |
| `Space` | joue une voix dans la liste de `/voice` |
| `Ctrl-C` | arrête une lecture ; deux fois : ferme le studio |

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
| `/setup` | apporte le modèle de voix : connexion, conditions, téléchargement |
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
| `zelya` | anglais, voix de femme jeune, claire et vive |
| `nerisa` | anglais, voix de femme calme et nette |
| `velmira` | anglais, voix de femme régulière, à l’accent britannique |
| `corvan` | anglais, voix d’homme grave et ferme |
| `kaelor` | anglais, voix d’homme douce et chaleureuse |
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
| `ACCESS NEEDED` | Tapez `/setup` dans le studio ou lancez `mertvox setup`. |
| `NO CONNECTION` | Vérifiez la connexion internet et réessayez. Un téléchargement interrompu reprend. |
| `out of memory` | Fermez les autres programmes gourmands et réessayez. |
| `command not found: mertvox` | Ouvrez une nouvelle fenêtre de terminal. Si cela n'aide pas, relancez la ligne de l'installation. |
| `the end may be broken` | Cette prise est bien plus longue que les autres. Faites-en de nouvelles avec `/again`. |
| autre chose | Lancez `mertvox doctor` : il trouve le problème et dit comment le résoudre. |

## Mettre à jour et supprimer

Pour mettre à jour, relancez la ligne de l'installation. Pour supprimer MertVox :

```bash
uv tool uninstall mertvox
```

Le modèle de voix se trouve dans le dossier `~/.cache/huggingface`. Supprimez le dossier `models--mertturedu--mertvox` dans `hub` pour récupérer la place.

## Bon à savoir

La qualité varie d'une prise à l'autre et n'atteint pas celle des meilleures voix commerciales. Les voix turques ont été évaluées par une seule personne. Aucun locuteur natif n'a encore évalué les autres langues.

La voix est produite par une IA : dites-le à vos auditeurs et n'imitez pas une personne réelle sans autorisation.

Sources et licence: [NOTICE](../NOTICE) · [LICENSE](../LICENSE)
