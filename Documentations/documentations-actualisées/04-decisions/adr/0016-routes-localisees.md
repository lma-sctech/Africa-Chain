# 0016 — Conservation des segments de rubriques localisés

- **Statut :** Accepté
- **Date :** 10 décembre 2026
- **Décideur :** Porteur du projet
- **Décision liée :** ADR 0005 — Langues dans la structure

## Contexte

Le frontend utilise déjà des segments de rubrique localisés par langue. L’instruction
de résorption des écarts proposait de les remplacer par des segments français identiques
pour `fr`, `en` et `ar`. Ce changement affecterait les URL publiques existantes et les
liens partagés.

## Options examinées

1. Conserver les segments localisés actuellement utilisés.
2. Employer des segments français communs à toutes les locales.

## Décision

Conserver les segments localisés de rubrique existants :

| Rubrique | Français | English | العربية |
|---|---|---|---|
| Actualités | `actualites` | `news` | `الأخبار` |
| Réglementation | `reglementation` | `regulations` | `التنظيمات` |
| Ressources | `ressources` | `resources` | `الموارد` |
| Glossaire | `glossaire` | `glossary` | `المعجم` |
| Agenda | `agenda` | `events` | `الفعاليات` |

La liste canonique reste celle de `frontend/lib/content-sections.ts`. Cette décision ne
valide pas à elle seule une nouvelle structure pour les pages de détail : tout changement
de chemin devra préserver les URL déjà publiées ou fournir des redirections vérifiées.

## Conséquences

- Ne pas remplacer les slugs de rubrique anglais ou arabes par des segments français.
- Les tests de routes et de navigation doivent couvrir les trois locales, dont l’arabe RTL.
- Une éventuelle migration des URL de détail doit être traitée séparément avec canonical,
  redirections et vérification des liens existants.
