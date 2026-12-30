# Le journal de Bob

Cinq éditions par jour, écrites à partir de flux RSS, envoyées sur Telegram et gardées dans le vault Obsidian (`Bob/Journal/`).

| Heure | Édition |
| --- | --- |
| 8 h | Veille IA, numérique, environnement, mode |
| 13 h | News |
| 19 h | News, médias étrangers et lectures longues |
| 19 h 30 | Présidentielle, candidat par candidat, avec ce que dit leur camp |
| 19 h 45 | Politique hors campagne |

- `sources.json` contient les médias, les candidats, les figures de leur camp et les mots recherchés. C'est le seul fichier à modifier pour changer le contenu.
- `journal.py` fait tout le reste, sans dépendance à installer. Lancé sans rien, il affiche ses commandes.
- Claude reçoit des articles numérotés et rend des numéros. Le programme pose les liens.
- Le nombre de médias sur un sujet n'est pas un critère d'importance.
- 🎓 signale un média pris en charge par l'extension Ophirofox, qui ouvre l'article dans Europresse.
- Chaque média apparaît une fois par sujet, avec son article le plus important et le nombre de ses articles entre parenthèses.
- `messages_telegram`, dans `sources.json`, fixe le nombre maximal de messages par édition. Le vault reçoit toujours l'édition complète.
- `courriel.py` envoie chaque édition complète en newsletter HTML, une fois l'adresse réglée avec `journal.py mail ADRESSE`. L'adresse reste sur le serveur.
