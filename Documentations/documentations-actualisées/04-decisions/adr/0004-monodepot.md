# 0004 — Monodépôt et structure (T-09)

- **Statut :** Accepté le 01/12/2026 (décision du porteur)
- **Date :** 29/11/2026

## Contexte

Le schéma OpenAPI du backend génère les types du frontend. Les deux doivent évoluer ensemble.

## Options

1. Un monodépôt : `backend/`, `frontend/`, `infra/`, `docs/adr/`.
2. Un dépôt par application.

## Choix

Option 1, avec la structure de l'architecture §11 :

| Partie | Dossiers |
| --- | --- |
| Backend | `backend/config`, `backend/apps/*` |
| Frontend | `frontend/app/[locale]`, `frontend/components`, `frontend/lib/api` (client généré), `frontend/messages` |
| Infrastructure et décisions | `infra/`, `docs/adr/` |

`Documentations/`, `claude-engineering/` et `maquette-v2/` restent inchangés.

## Conséquences

- Le schéma `frontend/lib/api/openapi.yml` et ses types sont commités. La CI échoue s'ils
  divergent du backend.
- Une seule CI construit et teste les deux applications.
