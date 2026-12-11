# 0010 — Hébergement (T-04)

- **Statut :** Proposé
- **Date :** 01/12/2026
- **Échéance :** S11 de la phase 0 (15 février 2027), après l'avis juridique (C4)

## Contexte

La préproduction (critère V-21 du sprint 0) et la production attendent ce choix. Chaque hébergeur est un sous-traitant, et un hébergement hors du Maroc est un transfert à valider au regard de la loi 09-08.

## Options (architecture §10)

| Option | Avantages | Limites |
| --- | --- | --- |
| A. Cloud européen en France (Scaleway, OVHcloud) : PostgreSQL managé, une ou deux VM sous Docker Compose, stockage objet | Simple, latence correcte depuis le Maroc, cadre RGPD, coûts prévisibles | Transfert hors du Maroc à valider |
| B. Hébergeur au Maroc | Données sur le territoire | Offre managée à vérifier, plus d'exploitation |
| C. Plateformes gérées (Vercel, plateforme d'applications) | Presque aucune exploitation | Données chez plusieurs fournisseurs, souvent hors UE ; coûts moins prévisibles |

## Choix proposé

Option A, sous réserve de l'avis juridique. Les images Docker (GHCR) et Compose restent déplaçables vers l'option B si l'avis l'exige.

## Conséquences

- En attendant, le stockage objet est simulé par MinIO en local (ADR 0015), avec les mêmes variables `AWS_*` qu'en production.
- Le lot L5 prépare `docker-compose.prod.yml` sans dépendre du fournisseur.
- La préproduction sera déployée à chaque fusion sur `main` dès que le choix sera fait.
