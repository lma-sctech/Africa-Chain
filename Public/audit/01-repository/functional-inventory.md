# Inventaire fonctionnel au 29 décembre 2026

La vérification statique confirme une correspondance entre fichiers. Aucun parcours utilisateur n’a été exécuté. Les états concernent le dépôt.

| Fonction | État | Preuve et limite |
|---|---|---|
| Structure des langues | Implémentée et vérifiée statiquement | frontend/messages/*.json, 171 chemins identiques, trois locales dans i18n/routing.ts |
| Contenus, rubriques, détail, agenda et réglementation | Présente mais non vérifiée en exécution | cms/models.py, config/api.py, lib/content-sections.ts, app/[locale]/[slug]/page.tsx |
| Rédaction et approbation séparées | Présente mais non vérifiée | configure_access_roles.py, workflows.py, cms/tests.py:103,195 |
| Aperçu | Implémentée partiellement | cms/tests.py:542 et app/api/preview/route.ts, destination française fixe |
| Recherche unifiée | Présente mais non vérifiée | lib/search.ts, app/[locale]/recherche/page.tsx, limites de résultats |
| Inscription, vérification, session, profil, réinitialisation | Présente mais non vérifiée | accounts/api_views.py, e2e/accounts.spec.ts. Dépend du courrier |
| Annuaire, filtres, revendication et suivi | Présente mais non vérifiée | directory/api_views.py, admin.py, app/[locale]/annuaire. Deux indicateurs désactivés par défaut dans Compose |
| Taxonomie partagée | Implémentée et vérifiée pour la structure | taxonomy/models.py et migrations directory 0003–0004. Données non contrôlées |
| Collecte automatisée et import SC-Hub-1 | Documentée uniquement pour la passerelle | 08-integrations/sc-hub-1/README.md:3 et config/urls.py. Aucune route d’import enregistrée |
| Tâches Celery métier | Absentes des déclarations recherchées | config/celery.py et recherche de décorateurs, infrastructure du worker présente |
| Maquette et identité finale | À clarifier | 07-prototypes/maquette-v2 et commentaire de components/site-header.tsx:31 sur le logo |
| Déploiement depuis GitHub Actions | Absent du workflow inspecté | ci.yml publie des images. Un mécanisme externe reste possible |
| Disponibilité publique et reprise | À clarifier | ADR 0010 proposé, plan de continuité et observations SSH dans le volet infrastructure |
