# Documentation Africa-Chain

Ce dossier est la référence documentaire active du dépôt. Il distingue les décisions acceptées, les faits vérifiés dans le code, les hypothèses produit, les tâches ouvertes et les traces historiques.

## Parcours de lecture

1. [Charte documentaire](00-gouvernance/charte-documentaire.md) : règles de rédaction, de preuve et de maintenance.
2. [Ligne directrice produit](01-produit/ligne-directrice.md) : objectif, périmètre et principes qui guident les choix.
3. [Architecture et données observées](02-architecture/architecture-et-donnees.md) : état « as built », avec limites et date d’observation.
4. [Contrat API Wagtail](03-contrats/api-wagtail-headless.md) : contrat consommé par le frontend.
5. [Décisions d’architecture](04-decisions/adr/README.md) : décisions acceptées et propositions encore ouvertes.
6. [Plan de continuité](05-suivi/PLAN_CONTINUITE_UI_SOCLE_BACKEND.md), [audit de complétude daté](05-suivi/audit-plan-continuite-2026-12-11.md) et [audit de la documentation](05-suivi/audit-reorganisation-documentaire-2026-12-11.md).
7. [Veille et politique de sources](06-referentiels/veille-et-sources.md) : cadrage, non preuve d’une collecte opérationnelle.
8. [Maquette v2](07-prototypes/maquette-v2/index.html) : prototype historique, non validé comme design final.
9. [Passerelle SC-Hub-1 → Africa-Chain](08-integrations/sc-hub-1/README.md) : audit de l’existant et contrat proposé ; aucun endpoint d’intégration n’est encore implémenté.

## Organisation

| Dossier | Contenu et statut |
| --- | --- |
| `00-gouvernance/` | Règles de qualité et de maintenance documentaire |
| `01-produit/` | Ligne directrice et cadrage produit |
| `02-architecture/` | Architecture et modèle de données observés |
| `03-contrats/` | Contrats d’API et d’intégration |
| `04-decisions/adr/` | Journal des décisions d’architecture |
| `05-suivi/` | Plan actif, audits datés et preuves |
| `06-referentiels/` | Référentiels de domaine, avec statut explicite |
| `07-prototypes/` | Maquettes qui ne valent pas spécification validée |
| **08-integrations/** | Contrats et guides de passerelle vers les systèmes externes; éléments proposés à arbitrer. |
Les anciens documents remplacés sont supprimés lorsqu’ils n’apportent plus de preuve ou de décision utile. Les audits datés consignent les états antérieurs nécessaires à la traçabilité.
