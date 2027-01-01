# Comparaison du dépôt et de l’hôte Sc-hub

**29 décembre 2026. Le serveur désigné contient un projet de collecte SC-Hub-1. La présence d’une instance web Africa-Chain en production n’est pas démontrée.** Le propriétaire confirme que Sc-hub est une machine de test en préproduction encore en développement. Cette comparaison porte sur cet environnement. La production reste hors du périmètre observé. Les fichiers comparés concernent donc deux périmètres. Un écart de périmètre ne suffit pas à établir une dérive de version.

| Axe | Dépôt Africa-Chain | Observation distante | Conclusion |
|---|---|---|---|
| Code | f319a10 et changements documentaires | /opt/africa-chain vide, ~/sc-hub-1 contient Scrapy | Pas de révision web comparable, INF-01 |
| Services | db, redis, backend, worker, frontend et mailpit dans docker-compose.yml | Quatre déclarations de collecte et réseau, huit scopes Docker actifs. Processus PostgreSQL et Redis visibles | Services supplémentaires par rapport au Compose local, affectation inconnue. Aucune absence applicative démontrée |
| Images | postgres:16-alpine, redis:7-alpine, Mailpit v1.33.1 et images dev. Cibles prod construites par CI | Déclarations Python et Scrapy dans SC-Hub-1. Inventaire Docker partiel sous sudo (D3) | Aucune comparaison de digest ou de tag effectivement lancé |
| Dépendances | Python 3.12, Django, Wagtail, Node 22 et Next | Base Python 3.12 et Scrapy 2.20.0 déclarés pour la collecte | Composants différents. Versions web installées inconnues |
| Configuration | Comptes activés localement par défaut, annuaire et demandes fermés. PUBLIC_ACCOUNTS_ENABLED consommée par Compose et absente des noms du modèle .env.example | Variables effectives des conteneurs non collectées | Impossible de déterminer les fonctionnalités ouvertes. Aucune valeur privée lue |
| Réseau | Publications locales 3000, 8000, 8025 et 1025 | Aucune de ces écoutes dans le relevé hôte. Aucun bloc ports dans les quatre manifestes SC-Hub | Différence entre déclarations et observation hôte, routage réel inconnu |
| Données | Volume local PostgreSQL et médias sur disque | Manifeste /opt/infrastructure déclarant PostgreSQL, Redis et RustFS (D3) | Aucun lien démontré avec les médias du CMS, OPS-01 |
| Contrat interservices | 08-integrations/sc-hub-1/README.md:3–11 propose une réception éditoriale via API sans accès SQL partagé | Sources d’extraction visibles. Aucun appel correspondant identifié dans le périmètre lisible | La collecte existe côté serveur. La passerelle reste documentaire côté Africa-Chain |
| Livraison | .github/workflows/ci.yml prévoit la publication sur main, ADR 0010 au statut proposé | Aucune preuve de déploiement d’une image de ce workflow | Pas de conclusion sur la parité ni sur l’accessibilité publique |

## Preuve nécessaire pour lever INF-01

Un inventaire autorisé reliant chaque service à son projet Compose, son image immuable, sa révision, son état et ses montages permettrait d’identifier une éventuelle cible web. Les noms de variables suffisent au premier rapprochement. Les valeurs confidentielles doivent rester sur l’hôte. Une comparaison de code nécessite ensuite une révision ou un artefact traçable des deux côtés.

Sources disponibles dans [les relevés SSH](../evidence/infrastructure/observations.md), [le complément SC-Hub](../evidence/infrastructure/sc-hub.md) et [les versions locales](../evidence/repository/versions.txt).
