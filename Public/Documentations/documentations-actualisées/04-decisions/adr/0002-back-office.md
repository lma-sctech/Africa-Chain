# 0002 — Emplacement du back-office (T-02)

- **Statut :** Accepté le 01/12/2026 (décision du porteur)
- **Date :** 29/11/2026

## Contexte

§E.1 hésitait entre un sous-domaine séparé et une section d'administration dans Next.js.
L'architecture (§3) recommande le back-office Wagtail sur `admin.`, avec MFA obligatoire.

## Options

1. Un back-office Wagtail sur un sous-domaine `admin.` séparé.
2. Une section d'administration dans Next.js.

## Choix

Option 1, à confirmer avec T-01. En développement, Django sert le back-office sur
`/cms/`. L'administration Django `/admin/` est **conservée en développement** (décision D-4).
Son sort sera tranché avec cette décision, avant la production.

## Conséquences

- Next.js ne contient aucun écran d'administration.
- Avant la production, il faudra mettre en place le sous-domaine `admin.` et la MFA, et décider du sort de `/admin/`.
