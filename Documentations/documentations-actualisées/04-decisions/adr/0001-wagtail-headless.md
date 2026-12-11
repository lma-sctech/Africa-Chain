# 0001 — Wagtail headless comme CMS (T-01, Q-06)

- **Statut :** Accepté le 01/12/2026 (décision du porteur)
- **Date :** 29/11/2026

## Contexte

Q-06 oppose un CMS existant et un développement maison. L'annuaire, les comptes et la bourse
vivront dans Django. Le back-office éditorial (HUB-17) a besoin de révisions, d'aperçu,
de planification et de workflow. L'architecture (§3) recommande Wagtail en mode headless,
sous réserve d'une preuve de concept au sprint 0.

## Options

1. Wagtail headless dans Django, avec des pages servies à Next.js par l'API v2.
2. Un CMS séparé (Strapi, Payload, WordPress), donc un second backend, une seconde base et un second modèle d'utilisateurs.
3. Un back-office entièrement maison, soit environ 6 à 8 semaines de plus pour des fonctions banales.

## Choix

Option 1, avec Wagtail ≥ 7.3 (la version 7.4.4 est installée). Django ne rend aucune page publique : il expose l'API
et le back-office `/cms/`. Next.js ne contient aucun écran d'administration.

## Bilan de la preuve de concept (sprint 0)

| Parcours | Résultat |
| --- | --- |
| Création et publication d'une `StandardPage` dans `/cms/` | Fonctionne |
| Affichage par Next.js en `/fr`, `/ar` (RTL) et `/en` | Fonctionne (`/<locale>/<slug>`) |
| Aperçu d'un brouillon servi par Next.js | Fonctionne (ADR 0007) |
| « Voir en ligne » et URL publiques Django | Redirigées vers le frontend, aucune erreur 500 |
| Résilience de l'accueil si l'API tombe | Texte de repli, réponse 200 |

Ce tableau résume une preuve de concept historique du sprint 0 ; il ne constitue pas une revalidation du worktree actuel. L’état présent est décrit dans l’[architecture observée](../../02-architecture/architecture-et-donnees.md) et le [dernier audit de complétude](../../05-suivi/audit-plan-continuite-2026-12-11.md).

## Conséquences

- Les contenus restent en français au sprint 0. wagtail-localize arrivera avec les traductions.
- L'équipe doit connaître Wagtail. La preuve de concept a montré que l'aperçu headless
  demande une vue d'API propre au projet.
