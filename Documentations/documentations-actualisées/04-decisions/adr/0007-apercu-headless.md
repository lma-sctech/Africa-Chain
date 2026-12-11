# 0007 — Aperçu headless et routage provisoire des pages Wagtail

- **Statut :** Accepté le 28/11/2026, provisoire jusqu'à L1 (décisions DA-1 à DA-3, D-6)
- **Date :** 28/11/2026, complété le 29/11/2026

## Contexte

En mode headless, Django ne rend pas les pages. Le back-office doit pourtant afficher l'aperçu
d'un brouillon, et le lien « Voir en ligne » doit mener au frontend.

## Choix

1. **wagtail-headless-preview 0.9.0**, avec `HeadlessMixin` sur `StandardPage`. Le paquet crée un
   jeton d'aperçu et redirige le panneau d'aperçu vers `FRONTEND_BASE_URL/api/preview`.
2. **Le paquet ne fournit aucun point d'API d'aperçu.** Son README donne un exemple de vue à
   recopier : c'est `backend/config/api.py` (`PagePreviewAPIViewSet`), publiée sur
   `/api/v2/page_preview/`. Sans `content_type` ni `token`, elle répond 400. Avec un jeton invalide, elle répond 404.
3. Côté Next.js, `app/api/preview/route.ts` vérifie les paramètres et redirige (307) vers
   `/fr/apercu`. Cette page affiche le brouillon avec un bandeau et n'est pas indexée.
4. `serve` redirige vers `FRONTEND_BASE_URL/fr/<slug>/`, et `GET /` sur Django redirige vers
   `FRONTEND_BASE_URL`.
5. **Routage provisoire** : `app/[locale]/[slug]` résout une `StandardPage` par son slug. La page est rendue
   à chaque requête (`force-dynamic`, `no-store`). Le routage définitif arrivera en L1.

## Conséquences

- `FRONTEND_BASE_URL` est aussi lu par le frontend. Il sert à construire la redirection de
  `/api/preview` derrière Docker, où l'origine vue par Next.js n'est pas celle du navigateur.
- Les appels à l'API Wagtail ont un délai de 5 s. Si l'API est lente ou indisponible, les routes
  `[slug]` et `apercu` renvoient une erreur 500 ; seul l'accueil a un texte de repli. Une page
  d'erreur propre est prévue en L1.
- L'aperçu se fait toujours en français, ce qui est cohérent avec des contenus uniquement en français.
- L'aperçu est chargé dans une iframe du back-office, donc le frontend n'envoie pas
  `X-Frame-Options: DENY`. Les en-têtes de sécurité globaux seront posés avant la production.
