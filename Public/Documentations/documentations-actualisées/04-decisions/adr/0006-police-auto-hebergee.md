# 0006 — Police Inter auto-hébergée avec @fontsource

- **Statut :** Accepté le 28/11/2026 (décision D-5 du porteur)
- **Date :** 28/11/2026

## Contexte

La maquette charge Inter depuis Google Fonts. Le projet exclut tout appel à Google
(données personnelles, transfert hors UE). Next.js propose `next/font`, qui auto-héberge
la police au build.

## Options

1. `next/font/google` : la police est téléchargée au build et servie par le site.
2. `@fontsource-variable/inter` : la police vient d'un paquet npm, importé dans `globals.css`.

## Choix

Option 2. Elle n'exige aucun accès réseau au build et reste indépendante de la version de Next.js.

## Conséquences

- Aucune requête ne part vers `fonts.googleapis.com`, ce qui est vérifié dans le HTML rendu.
- `next/font` reste une amélioration possible (préchargement, métriques de repli), reportable.
