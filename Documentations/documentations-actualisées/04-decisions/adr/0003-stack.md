# 0003 — Stack technique (T-03, D-06 complétée)

- **Statut :** Accepté le 01/12/2026 (décision du porteur)
- **Date :** 29/11/2026

## Contexte

L'architecture (§3) fixe la stack. Cet ADR consigne les versions réellement installées dans le
socle du sprint 0.

## Choix (versions installées le 29/11/2026)

| Couche | Choix |
| --- | --- |
| Backend | Python 3.12, Django 5.2.19 LTS, DRF 3.18, drf-spectacular 0.30 |
| CMS | Wagtail 7.4.4 (borne `>=7.3,<8.0`), wagtail-headless-preview 0.9.0 |
| Base et file | PostgreSQL 16 (`unaccent`, `pg_trgm`), Redis 7 |
| Tâches | Celery 5 et django-celery-beat (`DatabaseScheduler`) |
| Serveur de production | gunicorn 27, et whitenoise 6 pour les fichiers statiques |
| Frontend | Next.js 15.5.29 (App Router), React 19.1, TypeScript 5.9, next-intl 4.16 |
| Style | Tailwind CSS 3.4, avec les jetons tirés de `maquette-v2/styles.css` |
| Erreurs | Sentry (`sentry-sdk` 2, `@sentry/nextjs` 9.47) |
| Conteneurs et CI | Docker Compose, GitHub Actions, images GHCR |

Les dépendances Python sont bornées par version majeure, mais pas encore verrouillées.

## Conséquences

- Il faut verrouiller les dépendances Python (pip-tools ou uv) avant la production.
- La montée en Next.js 16 et Sentry 11 est reportée (ADR 0008).
- Le stockage objet S3 et django-allauth arriveront avec les lots qui en ont besoin.
