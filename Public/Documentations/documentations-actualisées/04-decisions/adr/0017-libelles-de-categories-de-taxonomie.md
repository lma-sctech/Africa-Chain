# 0017 — Libellés de catégories de taxonomie administrables en base

- **Statut :** Accepté
- **Date :** 2026-12-10
- **Décideur :** Porteur du projet
- **Décision(s) liée(s) :** ADR 0015 ; plan de résorption des écarts, §1

## Contexte

Le modèle proposé pour la taxonomie utilisait une liste fixe de valeurs `kind`, tandis
que l'API annuaire existante expose des catégories avec leurs libellés français, anglais
et arabe. Ces libellés sont des données éditoriales et doivent rester administrables,
sans perdre la compatibilité des filtres existants ni requalifier silencieusement les
taxonomies historiques.

## Options examinées

1. Libellés des catégories définis dans les catalogues d'interface : simple, mais non
   éditable dans l'administration et différent du contrat existant.
2. Modèle `TaxonKind` stocké en base, avec un code stable et des libellés localisés :
   conserve la gestion éditoriale et sépare l'identité technique du libellé.
3. Conserver les anciens modèles de taxonomie sans transition : évite une migration
   immédiate, mais maintient deux sources de vérité.

## Décision

Le porteur retient l'option 2. `TaxonKind` porte le code stable, les libellés
`fr/en/ar`, l'état actif et l'ordre ; `Taxon` référence un `TaxonKind`. Le code est
utilisé par les API et les filtres, tandis que les libellés restent éditables en base.

Lors de la reprise des anciennes taxonomies, seules les correspondances explicitement
connues sont mappées vers un code canonique (`type-acteur` vers `actor_type`). Un slug
inconnu est conservé comme code de catégorie distinct jusqu'à sa revue ; il n'est pas
forcé dans un autre type. Les modèles historiques ne sont supprimés qu'après validation
de la reprise et de la compatibilité.

## Conséquences

- Adapter le plan et le modèle cible : `Taxon.kind` devient une FK vers `TaxonKind`, pas
  un choix fixe codé dans l'application.
- Conserver les libellés des catégories dans la base et maintenir la forme des anciennes
  réponses API pendant la transition.
- Les données de taxons et leurs libellés continuent d'être administrables ; les
  migrations ne chargent pas de taxons éditoriaux fictifs.
- Les migrations de copie restent non destructives ; la suppression des tables héritées
  est reportée à une migration séparée après sauvegarde et validation.

## Validation

- [x] Décision validée par le porteur.
- [x] Hypothèses vérifiées dans le dépôt ; les tables locales de pays, catégories,
  termes et organisations étaient vides au moment de la décision.
- [x] Plan de taxonomie mis à jour.
