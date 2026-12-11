# 0009 — Prototype de collecte (T-11)

- **Statut :** Proposé
- **Date :** 01/12/2026

## Contexte

L'architecture (§14) désigne la collecte des sources officielles sans flux comme le plus gros risque technique : pages qui changent de structure, PDF scannés. T-11 prévoyait un prototype jetable de deux semaines en phase 0, hors du dépôt, sur 5 sources (1 RSS, 2 HTML, 2 PDF). L'inventaire `Documentations/sources infos v1.md` ne compte presque aucune source RSS.

Depuis l'ADR 0015, le lot L2 peut commencer avant la revue de porte.

## Options

1. Prototype jetable hors du dépôt, comme prévu (S5–S6).
2. Pas de prototype : on découvre les difficultés en L2.
3. Remplacer le prototype par **les premières étapes de L2**, sur 5 sources réelles, avec les mêmes mesures.

## Choix proposé

Option 3. Les collecteurs de L2 (étapes L2.2 et L2.3) sont d'abord appliqués à 5 sources de la shortlist. Les mesures sont celles de T-11 :

- taux de succès ;
- temps de mise au point par source ;
- changements de structure observés.

La première source RSS disponible remplace l'une des pages HTML. Le bilan d'une page est versé au dossier de porte. Les collectes restent en local et ne sont pas publiées (ADR 0015).

## Conséquences

- Aucun code jetable : la mise au point sert directement au produit.
- Le bilan arrive plus tôt que prévu et éclaire C4 (inventaire) et le critère G3.
- Si l'ADR 0015 est refusé, on revient à l'option 1.
