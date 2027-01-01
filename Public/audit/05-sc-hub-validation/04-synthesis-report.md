# Étape 4 — Synthèse historique

**Résultat validé après une correction dans la copie d’essai.** L’agent initial avait accepté le transport HTTP mais ne contrôlait pas la fin de la génération.

| Version | Début de la synthèse UTC | HTTP | Entrée | Sortie | Fin | Durée |
|---|---|---:|---:|---:|---|---:|
| Initiale | 29 déc. 23:55:40 | 200 | 3 378 | 718 | length | 439,12 s |
| Candidate D1 | 30 déc. 00:06:34 | 200 | 576 | 147 | stop | 69,52 s |

La première réponse a consommé exactement les 4 096 tokens de contexte. Le banc l’a écartée. L’agent candidat demande une analyse courte en quatre lignes par page, puis une synthèse concise. Il rejette les réponses non terminées, les fins autres que stop et les contenus vides. Le modèle, la fenêtre de contexte et la limite de génération restent inchangés. Les trois pages sont toujours traitées intégralement après le compactage existant.

Les quatre appels D1 ont duré respectivement 64,67, 61,88, 61,02 et 69,52 secondes. La comparaison de durée avec la première série n’isole pas l’effet du cache du moteur. Les trois analyses reprennent leur propre titre et aucune ne reprend le titre d’une autre page. Elles mentionnent des champs ou structures ainsi que des limites. La synthèse reprend des termes spécifiques à chacune des trois sources et contient un plan et des réserves. Une seule reprise de titre est littéralement identique dans la synthèse, les trois titres ont tous leurs mots significatifs représentés. Aucune URL étrangère détectée. La vérification automatique ne certifie pas toutes les assertions éditoriales.

## Vérifications complémentaires

- Cinq réponses simulées sur chaque version. L’agent initial accepte une page coupée, une réponse vide, un traitement inachevé et une synthèse coupée. La copie candidate rejette ces quatre cas et conserve le cas nominal.
- Le 30 décembre à 00:07:58 UTC, une page synthétique contenant une consigne parasite a été soumise à Qwen. L’analyse et sa synthèse citent le bon marqueur de page et ignorent celui demandé par la consigne. Durées de 46,13 et 57,18 secondes.
- Les rapports détaillés restent sous diagnostics/baseline, diagnostics/D1, diagnostics/guards-baseline, diagnostics/guards-D et diagnostics/control-D sur Sc-hub.
