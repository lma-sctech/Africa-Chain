# Étape 1 — Communication validée

Le 29 décembre 2026 à 23:31:11 UTC, Ollama 0.40.25 a répondu sur la boucle locale. Le modèle qwen3.5:4b était présent. Scrapy 2.20.0 et Python 3.12.16 ont fonctionné dans un conteneur temporaire sans accès réseau externe, avec la seule interface lo. Le spider de découverte a retourné trois pages HTTP 200 à partir d’un serveur HTML local.

| Essai consécutif | Temps | Tokens entrée / sortie | Preuve |
|---|---:|---:|---|
| Message minimal | 1,37 s | 21 / 5 | Réponse attendue |
| Paramètres de l’agent | 1,36 s | 37 / 5 | Réponse attendue |
| Titre de la page collectée | 5,72 s | 65 / 6 | Titre synthétique restitué |

Trois réponses terminées avec le motif stop. Le premier essai de la série précédente avait nécessité 7,90 s de chargement du modèle. Sa troisième réponse ne contenait pas le marqueur complet. Le test a été reformulé pour demander explicitement la copie exacte du titre avec les chiffres, puis les trois appels ont été rejoués. Aucun paramètre du modèle n’a été modifié.

Le chemin contrôlé va du spider au fichier de découverte, puis de Python sur l’hôte à Ollama. Le spider ne contacte pas Ollama directement dans le code examiné. Aucune liaison directe du conteneur isolé à l’hôte n’a été ouverte. Le dernier relevé ponctuel après chargement indiquait 1 361 Mio disponibles et aucun swap utilisé. Les sessions ne mesurent pas les pics instantanés.

Preuves distantes dans reports/01.json et diagnostics/smoke-initial.json. Le contrôle complet des requêtes de l’agent relève des étapes 3 et 4.
