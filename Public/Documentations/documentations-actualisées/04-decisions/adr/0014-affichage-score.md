# 0014 — Affichage du score de fiabilité (T-08)

- **Statut :** Proposé
- **Date :** 01/12/2026
- **Échéance :** revue de porte (1er mars 2027)

## Contexte

La note de cadrage prévoit trois scores de 0 à 100 (fiabilité, pertinence, importance), explicables. L'architecture (§7) calcule la fiabilité et l'importance en V1.0, avec leurs motifs et la version des règles. La pertinence attend le profil et les alertes (HUB-15, V1.1). Une note mal calibrée affichée trop tôt nuirait à la crédibilité du hub (R-26).

## Options

1. **A.** En V1.0, afficher la provenance (source, type de source, date, lien, sources corroborantes) et le palier de la source, sans note chiffrée. La note est calculée en interne et affichée après une période d'observation.
2. **B.** Afficher la note chiffrée et sa fiche de provenance dès la V1.0.
3. **C.** Aucun affichage avant la V1.1.

## Choix proposé

Option A. Le composant `FicheProvenance` n'affiche aucun chiffre. Les scores restent visibles dans le back-office, avec leurs motifs, pour calibrer les règles.

## Conséquences

- Le modèle de données est le même dans les trois options : passer à B plus tard ne change que l'affichage.
- L'importance sert en interne au tri du fil et au choix des éléments de la newsletter.
- Écart assumé avec la note de cadrage, qui affiche les trois scores.
