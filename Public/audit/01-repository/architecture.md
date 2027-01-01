# Architecture constatée le 29 décembre 2026

Le README décrit un socle local. L’arbre de travail f319a10 comporte 224 fichiers suivis et 10 fichiers hors index non ignorés avant audit. Les changements déjà présents concernent le sommaire documentaire, le glossaire et la proposition SC-Hub-1. [Inventaire par chemin et taille](../evidence/repository/fichiers.txt).

| Zone | Rôle vérifié | Entrées |
|---|---|---|
| frontend, 93 fichiers | App Router, rendu serveur, formulaires clients et relais HTTP | app/[locale], app/api, components, lib, i18n |
| backend, 77 | API, domaines métier, interfaces d’administration et tâches | config/urls.py, config/celery.py, apps |
| infra, 1 | Initialisation des extensions PostgreSQL | postgres/init.sql |
| Documentations, 58 | Produit, architecture, décisions, suivi, prototype et contrat d’intégration proposé | documentations-actualisées/README.md |
| Racine et CI, 5 | Démarrage local, conventions, modèle de variables et automatisation | docker-compose.yml, README.md, .github/workflows/ci.yml |

## Chemins de données

1. Le navigateur charge une route localisée. Le serveur Next interroge directement Wagtail pour les contenus et DRF pour l’annuaire. La recherche lance les deux lectures en parallèle (frontend/lib/search.ts).
2. Les formulaires passent par app/api puis lib/backend-proxy.ts. Django gère session, profil et persistance PostgreSQL. Le courrier local passe par Mailpit (config/settings.py et Compose).
3. Les rédacteurs travaillent dans /cms/. Les gestionnaires de l’annuaire utilisent /admin/. L’aperçu emprunte une route dédiée. Les images dérivées sont référencées par URL.
4. Redis sert de courtier et de stockage des résultats Celery. Beat utilise la base Django. Le workflow GitHub construit et prévoit la publication des images sur main après contrôle qualité. Aucun déploiement cible dans ce workflow.

Le document 02-architecture/architecture-et-donnees.md et le plan 05-suivi/PLAN_CONTINUITE_UI_SOCLE_BACKEND.md distinguent le socle et le lancement. Les fichiers 07-prototypes et 08-integrations ne sont pas des routes Next ou Django. Voir [comparaison](../03-repository-vs-production/discrepancies.md).
