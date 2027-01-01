# Africa-Chain · Synthèse du 29 décembre 2026

**Sc-hub sert aux tests de préproduction et reste en développement, selon le propriétaire.** Aucune instance de production distincte n’a été auditée. L’accès SSH au serveur Sc-hub est confirmé. Le projet de collecte est présent dans ~/sc-hub-1. Le répertoire /opt/africa-chain est vide et une session sudo authentifiée a confirmé la version du moteur Docker. Le dernier relevé D3 confirme huit conteneurs actifs, dont sept restent à identifier. Voir le [rapport de contexte](contexte-africa-chain.md). L’existence d’un déploiement web ailleurs ou sous forme d’images reste possible.

## État vérifié

- **Dépôt** — 234 fichiers inventoriés sur la base f319a10 avec changements documentaires préexistants. Les 71 fichiers Python passent l’analyse syntaxique. Le socle couvre la publication, l’annuaire, la recherche, les comptes et un parcours de revendication. Aucun test applicatif exécuté pendant cette mission.
- **Architecture** — Next.js et React servent trois langues. Django expose DRF v1 et Wagtail v2. PostgreSQL, Redis, Celery avec Beat et Mailpit composent l’environnement local avec les deux applications. La passerelle d’import SC-Hub reste une proposition. [Architecture](01-repository/architecture.md) et [inventaire fonctionnel](01-repository/functional-inventory.md).
- **Serveur** — Ubuntu 26.04.1 LTS, quatre processeurs logiques, 5 142 Mio de mémoire disponible, racine occupée à 43 %, aucune unité systemd défaillante au relevé. Docker, SSH, UFW et Fail2ban actifs. Treize erreurs visibles sur 24 heures dont sept pour chrony. Horloge synchronisée. [Observations SSH](evidence/infrastructure/observations.md).
- **Services** — Huit unités de portée Docker observées. Quatre manifestes SC-Hub-1 lisibles décrivent deux services Scrapy, une passerelle et une surveillance de proxy. Les processus PostgreSQL et Redis ne sont pas attribuables avec certitude. Aucune preuve de santé de Django, Next.js, Celery ou de la base applicative. [Étude SC-Hub](02-infrastructure/sc-hub.md).
- **Écarts** — Les fichiers du serveur et le Compose local couvrent des fonctions différentes. Aucune divergence de code ni absence de service web établie. Les versions déployées, indicateurs de fonctionnalités et publications Docker restent inconnus. [Comparaison détaillée](03-repository-vs-production/discrepancies.md).

## Risques et anomalies

| Critique | Élevée | Moyenne | Faible | Information | Total |
|---|---|---|---|---|---|
| 0 | 3 | 9 | 3 | 2 | 17 |

Ces nombres incluent les limites de vérification et les risques potentiels. **Aucune anomalie critique confirmée.** Les trois entrées élevées concernent l’identification du déploiement, la reprise non démontrée et le risque conditionnel d’utiliser le Compose de développement en production.

Deux anomalies confirmées par lecture du code méritent un suivi. Un échec SMTP à l’inscription laisse un compte inactif et une réponse invitant à consulter la messagerie. L’API de taxonomie accepte trois paramètres absents du contrat généré. La dette concerne également les sondes, le classement des pays, l’adressage des pages et la reproductibilité des versions Python.

## Décisions prioritaires

1. **INF-01 et SEC-04** — Obtenir la correspondance entre services, images, révisions et environnement, puis vérifier le filtrage effectif et la terminaison TLS.
2. **OPS-01 et SEC-01** — Exiger les preuves de reprise base et médias et vérifier le manifeste dédié à l’exploitation.
3. **APP-01** — Tester l’indisponibilité du courrier et prévoir une reprise supervisée.

Restent non vérifiés les droits effectifs complets, les règles réseau détaillées, les journaux applicatifs, les sauvegardes distantes, l’état des migrations, les vulnérabilités de dépendances et les parcours en exécution. Aucune correction, installation, migration, modification de service ou de configuration effectuée.

[Registre des 17 constats](04-risks-and-recommendations/critical-findings.md) · [Feuille de route P0 à P3](04-risks-and-recommendations/roadmap.md) · [Index](README.md)
