# Audit Africa-Chain et Sc-hub

**[Validation multisite SC-Hub-1 du 30 décembre](05-sc-hub-validation/08-final-assessment.md)** — Deux campagnes réussies sur données synthétiques, correctif installé sur Sc-hub et origine du 400 historique toujours ouverte. Ces essais ultérieurs sont distincts de l’audit initial en lecture seule.

[Derniers essais de SC-Hub-1 et point de reprise](02-infrastructure/derniers-tests-sc-hub.md) — Campagne multisite, changements de l’agent et audit rapide du 29 décembre.

**[Rapport de contexte Africa-Chain](contexte-africa-chain.md)** — Finalité, périmètre V1, état du développement, rôle de SC-Hub-1 et prochain jalon. Le relevé D3 des [preuves SSH](evidence/infrastructure/observations.md) complète les premières inspections sans privilèges.

Visite du 29 décembre 2026 en lecture seule. Commencer par la [synthèse](00-executive-summary.md), puis consulter la [comparaison](03-repository-vs-production/discrepancies.md) et les [priorités](04-risks-and-recommendations/roadmap.md).

## Périmètre et interprétation

Le dépôt désigne l’arbre local avant création de ce dossier. Les chemins courts backend et frontend partent de sa racine. La documentation numérotée est sous Documentations/documentations-actualisées. Les observations serveur concernent Sc-hub, environnement de test en préproduction encore en développement selon le propriétaire. Aucun serveur de production distinct n’a été inspecté.

Un fait vérifié correspond à un fichier, un calcul ou une observation. Une anomalie confirmée résulte d’un écart démontré. Un risque potentiel décrit un effet conditionnel. Une hypothèse nécessite un test. Un élément inaccessible a rencontré une limite de droits. Un élément non audité n’a pas fait l’objet d’un contrôle. Les priorités classent le travail proposé indépendamment de la confiance et de la gravité.

Les identifiants et décomptes font foi dans le [registre unique](04-risks-and-recommendations/critical-findings.md). Les autres rapports renvoient aux mêmes entrées. Les références S1 à B1 désignent les observations SSH datées. Aucune instruction de la feuille de route n’a été appliquée.

## 01-repository

- [Contrats et flux HTTP](01-repository/api-audit.md)
- [Architecture constatée le 29 décembre 2026](01-repository/architecture.md)
- [Backend Django et Wagtail](01-repository/backend-audit.md)
- [Données et intégrité](01-repository/database-audit.md)
- [Versions, qualité et tests](01-repository/dependencies-quality.md)
- [Frontend Next.js](01-repository/frontend-audit.md)
- [Inventaire fonctionnel au 29 décembre 2026](01-repository/functional-inventory.md)
- [Contrôles applicatifs](01-repository/security-audit.md)

## 02-infrastructure

- [Sauvegarde et reprise](02-infrastructure/backup-recovery.md)
- [Docker](02-infrastructure/docker-audit.md)
- [Réseau et publication](02-infrastructure/network-audit.md)
- [Capacité et charge](02-infrastructure/resources-performance.md)
- [SC-Hub-1 sur le serveur désigné](02-infrastructure/sc-hub.md)
- [Contrôles d’hôte](02-infrastructure/security-audit.md)
- [Serveur indiqué comme Sc-hub](02-infrastructure/server-inventory.md)
- [Attribution des services](02-infrastructure/services-audit.md)

## 03-repository-vs-production

- [Comparaison du dépôt et de l’hôte Sc-hub](03-repository-vs-production/discrepancies.md)

## 04-risks-and-recommendations

- [Registre unique des constats · 29 décembre 2026](04-risks-and-recommendations/critical-findings.md)
- [Feuille de route · 29 décembre 2026](04-risks-and-recommendations/roadmap.md)
- [Risques de sécurité · 29 décembre 2026](04-risks-and-recommendations/security-risks.md)
- [Dette technique · 29 décembre 2026](04-risks-and-recommendations/technical-debt.md)

## evidence/repository

- [fichiers.txt](evidence/repository/fichiers.txt)
- [Contrôles locaux du 29 décembre 2026](evidence/repository/methode.md)
- [python.txt](evidence/repository/python.txt)
- [routes.txt](evidence/repository/routes.txt)
- [versions.txt](evidence/repository/versions.txt)

## evidence/infrastructure

- [Relevés SSH filtrés du 29 décembre 2026](evidence/infrastructure/observations.md)
- [Complément SSH · 29 décembre 2026 UTC](evidence/infrastructure/sc-hub.md)
