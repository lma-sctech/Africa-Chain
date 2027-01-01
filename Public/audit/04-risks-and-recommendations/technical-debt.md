# Dette technique · 29 décembre 2026

Les références correspondent au [registre unique](critical-findings.md). Les sujets ci-dessous ne sont pas des constats additionnels.

| Chantier | Arbitrage et ordre de travail | Validation attendue |
|---|---|---|
| Livraison et exploitation | INF-01, DEP-01, OPS-02. Identifier la révision livrée avant de comparer les paquets et les sondes | Inventaire lié à une image et tests de panne contrôlés |
| Domaine et API | DB-01, API-01. Aligner les règles de pays puis documenter les filtres effectifs | Tests de saisie, schéma généré et clients cohérents |
| Parcours | APP-01, UI-01, UI-02, UI-03. Priorité au courrier et à l’adressage stable | Parcours en panne SMTP, collisions et revue des trois langues |
| Entretien | QUAL-01 et PERF-01. Vérifier les consommateurs du client généré avant toute suppression. Conserver les relations historiques tant que la bascule de données reste non vérifiée | Tests de migration sur copie dédiée et mesures comparables |

Le plan de continuité et l’ADR 0010 constituent des sources de cadrage. Les preuves historiques du plan ne certifient ni l’arbre local actuel ni l’environnement visité.
