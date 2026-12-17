# 0018 — Frontière entre Africa-Chain et le projet de collecte

- **Statut :** accepté par le porteur le 16/12/2026
- **Décideur :** porteur produit
- **Portée :** périmètre du dépôt Africa-Chain et intégration ultérieure

## Contexte

La vision produit d’Africa-Chain est celle d’un hub de veille éditoriale, de connaissance et de ressources. La collecte et le traitement de l’information seront assurés par un autre projet. Les anciens documents de cadrage prévoyaient toutefois un lot de collecteurs et un prototype dans le périmètre d’Africa-Chain, ce qui créait une ambiguïté de responsabilité.

## Décision

1. Le dépôt Africa-Chain ne développe ni collecteur, ni pipeline de collecte ou de traitement automatisé.
2. Le lancement s’appuie sur des contenus éditoriaux saisis et validés ainsi que sur des imports manuels du glossaire et des données d’annuaire fournis par le porteur.
3. Africa-Chain reste responsable de la structuration, de la validation éditoriale, de la publication, de la présentation et de la gouvernance des données dans le hub.
4. Le projet externe reste responsable de la collecte et du traitement de l’information. Il ne publie pas directement dans le hub en contournant ses règles éditoriales.
5. Une intégration éventuelle fera l’objet d’un contrat et d’un plan distincts. Le contrat précisera les données et identifiants échangés, la provenance, les droits, l’état de validation, les mises à jour et retraits, la sécurité et le traitement des erreurs.

## Conséquences

- Les tâches de registre de sources, collecteurs, ingestion, déduplication, scoring ou supervision de collecte ne sont pas des tâches du présent dépôt.
- Les tâches de publication dans Africa-Chain restent soumises aux règles de provenance, de droits, de relecture et de gouvernance définies pour le hub.
- L’ancien ADR 0009 relatif à un prototype de collecte est supprimé ; les lots correspondants de l’ancien plan ne sont plus des étapes de réalisation d’Africa-Chain.
- La vision produit V2 et le plan de continuité décrivent le séquencement restant dans le périmètre du projet.

## Références

- [Vision produit et feuille de route V2](../../01-produit/vision-et-feuille-de-route-v2.md)
- [Plan de continuité](../../05-suivi/PLAN_CONTINUITE_UI_SOCLE_BACKEND.md)
