# 0005 — Langues dans la structure (T-10, Q-18)

- **Statut :** Accepté le 01/12/2026 (décision du porteur)
- **Date :** 29/11/2026

## Contexte

L'arabe et l'anglais sont prévus (§E.6), mais Q-18 n'a pas encore confirmé quelles langues
seront remplies au lancement.

## Choix

- Les routes `/fr`, `/ar` et `/en` existent dès le sprint 0 (next-intl), avec un préfixe toujours présent et `fr` par défaut.
- `<html lang dir>` est dynamique : `rtl` pour l'arabe.
- Le CSS n'emploie que des propriétés logiques, contrôlées par `npm run lint`.
- Les textes d'interface sont dans `frontend/messages/{fr,ar,en}.json`, sans texte en dur.
  Seule exception, justifiée : `app/global-error.tsx`.
- Les contenus Wagtail sont en français seulement, sans wagtail-localize au sprint 0.

## Conséquences

- Les traductions arabes et anglaises de l'interface sont à faire relire par un locuteur.
- Une police arabe adaptée reste à choisir (reportable).
- Le sélecteur de langue renvoie à l'accueil de la langue choisie. Conserver le chemin courant est reporté.

## Addendum — Q-18 pour le lancement

- **Décision du porteur :** français, anglais et arabe sont visés au lancement de la V1.0.
- Les trois locales restent disponibles dans le frontend et le CMS. Les textes effectivement publiés dans chaque langue doivent être traduits et relus ; une version absente ne doit pas être présentée comme une traduction.
- L’arabe conserve le rendu RTL. La couverture des contenus éditoriaux et le processus de relecture doivent être intégrés au cadrage éditorial.
