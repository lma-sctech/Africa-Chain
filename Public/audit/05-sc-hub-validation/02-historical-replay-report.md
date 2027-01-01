# Étape 2 — Entrées du rejeu validées

Le 29 décembre 2026 à 23:31:41 UTC, les trois entrées historiques du second site ont été chargées sur le serveur sans télécharger de page. Trois URL distinctes, trois statuts 200 archivés et 90 candidats conservés.

| Page | Octets JSON avant | Octets JSON après | Champs distincts | Candidats |
|---|---:|---:|---:|---:|
| 1 | 59 011 | 6 763 | 21 | 30 |
| 2 | 60 535 | 7 376 | 23 | 30 |
| 3 | 56 575 | 6 873 | 22 | 30 |

Mesure par tableau d’une page sérialisé en UTF-8 sans indentation. Les tests comparent sélecteurs, comptages et références des champs CSS et types. Les limites de 8 titres, 6 liens, 250 caractères de description et 80 caractères par exemple ont été contrôlées.

Le banc rejette les entrées vides, une page sans identifiant de ressource et le JSON invalide avant appel au modèle. Le compactage accepte une description absente et zéro candidat. Ces protections de test ne prouvent pas que tous les chemins de l’application valident déjà ces cas. Le rejeu des appels réels est détaillé aux étapes 3 et 4.

Preuve distante dans reports/02.json.
