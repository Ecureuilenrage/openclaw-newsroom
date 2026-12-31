# Le journal de Bob

Un journal personnel écrit cinq fois par jour à partir de flux RSS. Il arrive sur Telegram en version courte, par mail en newsletter complète, et se range dans un vault Obsidian.

Bob est un agent [OpenClaw](https://github.com/openclaw/openclaw) installé sur un vieux ThinkPad. Le journal passe par lui pour utiliser Claude et Telegram.

| Heure | Édition | Contenu |
| --- | --- | --- |
| 8 h 30 | Veille | IA, numérique, open source, environnement, mode et réparation |
| 13 h | News | France, monde, économie, société, sciences, culture |
| 19 h | News | La même chose, avec des médias étrangers et des lectures longues |
| 19 h 30 | Présidentielle 2027 | Candidat par candidat, avec ce que dit son camp |
| 19 h 45 | Politique | Gouvernement, Parlement et partis, hors campagne |

## Les principes

- **Aucun lien inventé.** Claude reçoit des articles numérotés et rend des numéros. C'est le programme qui pose les liens. Un sujet sans article réel est jeté.
- **Le nombre de médias ne fait pas l'importance.** Un média peut avoir l'info avant les autres, ou être seul à l'avoir.
- **Un lien par média et par sujet.** On voit son article le plus important et le nombre d'articles qu'il y consacre, par exemple « Libération (7) ».
- **Rien n'est caché.** Les articles non retenus sont listés en bas de l'édition complète.
- **Même traitement pour tous les partis.** Les candidats passent dans l'ordre alphabétique, et une tribune est présentée comme l'avis de son auteur.
- **Les médias étrangers restent dans leur langue**, avec une version française sauf pour l'anglais et l'allemand.

Les résumés sont écrits par une IA à partir des titres et des extraits. L'article fait foi.

## Comment ça marche

1. Toutes les 2 heures, le programme relève les flux et garde chaque article dans une base SQLite.
2. À l'heure d'une édition, il prend ce qui est arrivé depuis la précédente.
3. Claude regroupe les articles par sujet, les classe et les résume, sans outils ni accès aux fichiers.
4. Le programme ajoute les liens, puis attend l'heure juste pour envoyer la version courte sur Telegram et la version complète par mail. Tout est aussi rangé dans le vault.

Si Claude ne répond pas, un message Telegram prévient et les articles sont gardés pour l'édition suivante.

Si la messagerie refuse une newsletter, elle repart une seule fois en version texte, et un message clair remplace l'avis d'erreur brut.

Bob n'écrit pas le journal, mais il sait ce qui a été envoyé. Le programme tient un carnet, `Bob/Journal/Suivi.md`, et ajoute un paragraphe à son fichier `AGENTS.md`.

## Ce qu'il faut

- Linux avec systemd et Python 3.11 ou plus récent, sans paquet à installer
- OpenClaw dans Docker, dans `~/openclaw`, avec Telegram et Claude Code déjà connectés
- L'identifiant Telegram du lecteur dans `~/bob-veille/telegram-id`
- Un vault Obsidian dans `~/obsidian/vault`, avec un dossier `Bob`
- Pour la newsletter, une adresse mail et son mot de passe dans `~/.config/bob-mail-password`

Ces chemins sont ceux de mon serveur. Ils se changent dans `journal.py` et `courriel.py`.

## Installation

Récupérer le programme et tester chaque flux.

```bash
git clone -b journal-bob https://github.com/Ecureuilenrage/openclaw-newsroom ~/openclaw-newsroom
python3 ~/openclaw-newsroom/journal/journal.py flux
```

Régler l'adresse qui reçoit la newsletter. Elle reste sur le serveur, jamais dans ce dépôt.

```bash
python3 ~/openclaw-newsroom/journal/journal.py mail ADRESSE
```

Recevoir deux éditions d'essai.

```bash
python3 ~/openclaw-newsroom/journal/journal.py essai news19 presidentielle --telegram --mail
```

Installer les horaires quand l'essai convient.

```bash
python3 ~/openclaw-newsroom/journal/journal.py activer
```

## Commandes

| Commande | Effet |
| --- | --- |
| `flux` | Teste chaque flux, ne garde rien |
| `essai EDITION` | Écrit une édition sur les dernières 24 h et l'affiche. `--telegram` et `--mail` l'envoient |
| `mail ADRESSE` | Règle l'adresse de la newsletter. `mail non` l'arrête |
| `installer` | Met à jour les horaires, la veille mail et ce que Bob sait du journal |
| `activer` | Installe les horaires, puis demande quelles anciennes tâches de Bob arrêter |
| `arreter` | Retire les horaires et propose de remettre les anciennes tâches |
| `remettre` | Remet en marche une tâche de Bob arrêtée par erreur |
| `etat` | Montre ce qui a été relevé et envoyé, et les flux en panne |

Les éditions s'appellent `veille`, `news13`, `news19`, `presidentielle` et `politique`.

## Réglages

Tout le contenu se règle dans [`journal/sources.json`](journal/sources.json).

- `medias` contient les flux et l'édition où chacun sert
- `candidats` contient les candidats suivis et les figures de leur camp
- `mots_forts` et `mots_faibles` repèrent les articles de campagne. Il faut un mot fort, un nom connu ou deux mots faibles ensemble
- `messages_telegram` fixe le nombre maximal de messages par édition

Les goûts du lecteur s'écrivent dans `Bob/Journal/Mes consignes.md`, dans le vault. Le fichier est relu avant chaque édition.

## Lire les articles payants

Le signe 🎓 marque les médias pris en charge par [Ophirofox](https://github.com/lovasoa/ophirofox). Cette extension de navigateur ouvre l'article dans Europresse, avec un compte d'université ou de bibliothèque.

## Le contenu du dépôt

| Élément | Rôle |
| --- | --- |
| [`journal/journal.py`](journal/journal.py) | Relevé, tri, mise en page, envoi Telegram et horaires |
| [`journal/veille.py`](journal/veille.py) | Veille de la boîte mail de Bob, qui reconnaît les newsletters refusées |
| [`journal/courriel.py`](journal/courriel.py) | Newsletter HTML et envoi par mail |
| [`journal/sources.json`](journal/sources.json) | Médias, candidats et réglages |
| `scripts/`, `config/`, `assets/` | Le projet d'origine, que le journal n'utilise pas |

## Origine et licence

Ce dépôt est un fork d'OpenClaw Automated News Scanner, de Jacob Ben David, qui n'est plus maintenu. Il scannait l'actualité de l'IA en anglais. Le journal est un programme nouveau, qui en reprend trois idées, la mémoire des articles déjà vus, le profil éditorial et les retours du lecteur.

La documentation d'origine reste dans [`README.en.md`](README.en.md) et l'historique dans [`CHANGELOG.md`](CHANGELOG.md). Licence [MIT](LICENSE).
