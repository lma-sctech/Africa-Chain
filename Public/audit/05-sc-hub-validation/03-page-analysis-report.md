# Étape 3 — Analyse individuelle des pages historiques

Le 29 décembre 2026, la copie de l’agent initial a traité les trois pages sur le serveur avec Qwen 3.5 4B et une fenêtre de 4 096 tokens. Les pages ont été transmises séparément, sans nouvelle requête aux sites d’origine.

| Page | Début UTC | Durée | Tokens entrée / sortie | HTTP | Fin |
|---|---|---:|---:|---:|---|
| 1 | 23:32:08 | 472,82 s | 2 677 / 1 059 | 200 | stop |
| 2 | 23:40:01 | 461,23 s | 2 808 / 964 | 200 | stop |
| 3 | 23:47:42 | 477,72 s | 2 675 / 1 061 | 200 | stop |

Les trois analyses comportent des indications de structure et de limites. Pour vérifier leur attribution sans exporter les contenus, le banc a comparé les mots significatifs de chaque réponse aux titres et intertitres des trois pages. Chaque réponse partage le plus de termes avec sa propre source (18, 23 et 11 respectivement). Ce contrôle ne garantit pas à lui seul la justesse de chaque affirmation.

À 23:56:11 UTC, une simulation a rejoué la réponse de la page 1 puis renvoyé un HTTP 400 sur la deuxième page. Le banc a conservé le premier résultat, repéré la page en erreur et empêché la synthèse. Cette persistance par page relève du banc instrumenté. L’agent initial écrit son fichier global après la synthèse.

Les preuves restent dans diagnostics/baseline et diagnostics/retention sur Sc-hub. L’évaluation des marqueurs synthétiques et de la résistance aux consignes présentes dans les données est effectuée séparément.
