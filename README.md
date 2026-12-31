# Le journal de Bob

Un journal personnel écrit cinq fois par jour à partir de flux RSS. Il arrive sur Telegram en version courte, par mail en newsletter complète, et se range dans un vault Obsidian.

Bob est un agent [OpenClaw](https://github.com/openclaw/openclaw) installé sur un vieux ThinkPad. C'est lui qui tient le journal. Les éditions partent de son planificateur, entrent dans sa conversation, et on lui parle pour changer un horaire, un média ou un candidat.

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
4. Le programme ajoute les liens, puis attend l'heure juste. Le planificateur de Bob envoie la version courte sur Telegram, et la version complète part par mail. Tout est aussi rangé dans le vault.

Si Claude ne répond pas, un message Telegram prévient et les articles sont gardés pour l'édition suivante.

Si la messagerie refuse une newsletter, elle repart une seule fois en version texte, et un message clair remplace l'avis d'erreur brut.

Bob note les réactions du lecteur dans `Bob/Journal/Retours.md`. Le dimanche, il propose au plus trois ajustements et n'applique que ceux qui sont acceptés.

## Ce qu'il faut

- Linux et Python 3.11 ou plus récent, sur le serveur et dans la boîte Docker d'OpenClaw, sans paquet à installer
- OpenClaw dans Docker, dans `~/openclaw`, avec Telegram et Claude Code déjà connectés
- L'identifiant Telegram du lecteur dans `~/bob-veille/telegram-id`
- Un vault Obsidian dans `~/obsidian/vault`, avec un dossier `Bob`
- Le dossier `Bob` du vault, visible de Bob dans `workspace/obsidian/Bob`
- Pour la newsletter, une adresse mail et son mot de passe dans `~/.config/himalaya/password`, chez Bob

Ces chemins sont ceux de mon serveur. Ils se changent dans `journal.py` et `courriel.py`.

## Installation

```bash
git clone -b journal-bob https://github.com/Ecureuilenrage/openclaw-newsroom ~/openclaw-newsroom
python3 ~/openclaw-newsroom/journal/journal.py installer
```

`installer` copie le programme dans l'espace de travail de Bob, crée ses tâches programmées et lui donne la compétence `journal`. La même commande sert aux mises à jour, après un `git pull`. Les réglages déjà faits sont gardés.

L'adresse de la newsletter reste sur le serveur, jamais dans ce dépôt.

```bash
python3 ~/openclaw-newsroom/journal/journal.py mail ADRESSE
```

## Changer quelque chose

Le plus simple est de le dire à Bob, « décale la veille à 9 h », « ajoute Reporterre », « moins de faits divers ». Les mêmes commandes marchent sur le serveur.

| Commande | Effet |
| --- | --- |
| `etat` | Ce qui a été relevé et envoyé, et l'état des mails |
| `reglages` | Les horaires, les médias et les candidats |
| `flux` | Teste chaque flux, ne garde rien |
| `heure veille 09:00` | Change l'heure d'arrivée |
| `messages politique 2` | Nombre maximal de messages Telegram |
| `media ajouter NOM ADRESSE veille` | Ajoute un média, après avoir testé son flux |
| `media retirer NOM` | Retire un média |
| `candidat ajouter NOM PARTI` | Suit un candidat de plus, `candidat retirer NOM` l'enlève |
| `camp ajouter CANDIDAT PERSONNE` | Ajoute une figure, `camp retirer` l'enlève |
| `essai news19 --telegram --mail` | Envoie une édition d'essai sur les dernières 24 h |
| `serveur` | Retour en arrière, le journal repart de systemd et plus de Bob |

Les éditions s'appellent `veille`, `news13`, `news19`, `presidentielle` et `politique`. Un média va dans un ou plusieurs groupes, `veille`, `news`, `politique`, `fond` et `etranger`.

Les goûts du lecteur s'écrivent dans `Bob/Journal/Mes consignes.md`, dans le vault. Le fichier est relu avant chaque édition. Les valeurs de départ sont dans [`journal/sources.json`](journal/sources.json).

## Lire les articles payants

Le signe 🎓 marque les médias pris en charge par [Ophirofox](https://github.com/lovasoa/ophirofox). Cette extension de navigateur ouvre l'article dans Europresse, avec un compte d'université ou de bibliothèque.

## Le contenu du dépôt

| Élément | Rôle |
| --- | --- |
| [`journal/journal.py`](journal/journal.py) | Relevé, tri, mise en page, réglages et installation chez Bob |
| [`journal/veille.py`](journal/veille.py) | Veille de la boîte mail de Bob, qui reconnaît les newsletters refusées |
| [`journal/courriel.py`](journal/courriel.py) | Newsletter HTML et envoi par mail |
| [`journal/sources.json`](journal/sources.json) | Médias, candidats et réglages de départ |
| `scripts/`, `config/`, `assets/` | Le projet d'origine, que le journal n'utilise pas |

## Origine et licence

Ce dépôt est un fork d'OpenClaw Automated News Scanner, de Jacob Ben David, qui n'est plus maintenu. Il scannait l'actualité de l'IA en anglais. Le journal est un programme nouveau, qui en reprend trois idées, la mémoire des articles déjà vus, le profil éditorial et les retours du lecteur.

La documentation d'origine reste dans [`README.en.md`](README.en.md) et l'historique dans [`CHANGELOG.md`](CHANGELOG.md). Licence [MIT](LICENSE).
