# Contrat de l’API Wagtail consommé par le frontend

## Portée

L’API Wagtail est publiée sous `/api/v2/` par `WagtailAPIRouter`. Elle n’est pas incluse
dans le schéma OpenAPI DRF (`/api/schema/`). Le frontend l’appelle depuis
`frontend/lib/wagtail.ts`, avec `cache: "no-store"` et un délai d’attente de cinq secondes.
Les routes CMS et les routes publiques dépendant de l’API sont rendues en mode dynamique
(`force-dynamic`). Aucune revalidation périodique ni cache de contenu n’est configuré.
Cette politique évite de servir des publications ou dépublications obsolètes ; elle pourra
être revue si des mesures justifient un cache et si les invalidations sont testées.

Ce contrat décrit les champs et comportements actuellement consommés ; les modèles et
les tests backend restent la référence exécutable. Toute évolution des `api_fields`,
des types de pages ou des filtres doit mettre à jour ce document et les tests concernés.

## Pages publiques

`GET /api/v2/pages/` retourne des pages publiées. Les brouillons ne sont pas inclus dans
la liste publique ni dans les résultats de recherche. Les paramètres utilisés par le
frontend sont :

| Paramètre | Utilisation |
|---|---|
| `type` | Restreindre une liste à un type, par exemple `cms.RegulationPage`. |
| `slug` | Charger le détail d’une page par son slug. |
| `locale` | Restreindre les résultats à une locale Wagtail (`fr`, `en` ou `ar`). |
| `fields` | Demander uniquement les champs spécifiques à la page nécessaires au rendu. |
| `search` | Rechercher parmi les pages publiées de la locale demandée. |
| `child_of` | Limiter les pages aux enfants directs d’une page parente publiée ; utilisé par Actualités. |
| `order` | Ordonner les résultats avant l’application de `limit`/`offset` ; les réglementations sont triées par `issue_date` (dates nulles en dernier), Actualités par `first_published_at` et événements par `starts_at` (dates nulles en dernier). |
| `upcoming=true` | Pour une liste `EventPage`, exclure les événements datés dans le passé ; les dates absentes restent visibles après les événements datés. Utilisé avec `order=starts_at`, appliqué côté API avant `limit`/`offset`. |
| `limit`, `offset` | Pagination des listes ; le frontend demande le total pour construire les liens de page. |

La réponse de liste attendue par le client contient `items` et `meta.total_count`. Chaque
élément contient `id`, `title` et `meta` avec au minimum `type` et `slug`. Le frontend
consomme aussi `meta.locale` et `meta.first_published_at` lorsqu’ils sont présents.

Les champs spécifiques demandés par type sont :

| Type Wagtail | Champs publics demandés |
|---|---|
| `cms.StandardPage` | `intro` ; sert de page index CMS localisée pour la rubrique Actualités. |
| `cms.NewsPage` | `intro`, `body`, `source_name`, `source_url`, `issue_date`, `cover_image_rendition`, `cover_image_alt`, `cover_image_credit` |
| `cms.RegulationPage` | `intro`, `source_name`, `source_url`, `issue_date` |
| `cms.ResourcePage` | `intro`, `resource_type`, `resource_url` |
| `cms.GlossaryPage` | `intro`, `definition` |
| `cms.EventPage` | `intro`, `starts_at`, `ends_at`, `location`, `registration_url` |

Les propriétés de dates sont sérialisées par Wagtail et peuvent être nulles lorsqu’elles
sont facultatives. Les types et le parseur TypeScript sont définis dans
`frontend/lib/wagtail.ts`.

L’agenda public utilise `upcoming=true` avec `order=starts_at` : les dates passées sont
exclues des listes, les dates futures sont ordonnées chronologiquement et les événements
sans date apparaissent en dernier. Les pages de détail restent accessibles, y compris pour
un événement passé.

La rubrique Actualités est une route frontend qui résout la `StandardPage` index par son
slug localisé (`actualites`, `news` ou `الأخبار`) et liste uniquement ses enfants directs
`NewsPage` publiés dans la même locale. Les articles sont créés et publiés manuellement
dans Wagtail : titre, résumé, corps, source et URL sont renseignés par l’équipe éditoriale ;
la date d’origine et l’image sont facultatives. Si une image est choisie, son texte
alternatif est obligatoire ; le crédit est facultatif. Aucune collecte externe ni entrée
de démonstration n’est introduite. Si l’index n’existe pas, la rubrique présente l’état
vide.

Wagtail conserve en base les métadonnées et la relation vers l’image ; le fichier binaire
est conservé dans le stockage média configuré (local en développement, stockage de
production à confirmer). L’API expose une rendition `fill-1200x675` et le champ
`cover_image_rendition.full_url` doit être joignable par le navigateur du visiteur.
Les médias locaux ne sont servis par Django que lorsque `DEBUG` est actif.

### Saisie éditoriale manuelle

1. Dans Wagtail, créer et publier une page index `StandardPage` pour la locale visée,
   avec le slug de rubrique localisé.
2. Sous cet index, créer une page `NewsPage` et saisir le titre, le résumé, le corps,
   le nom et l’URL de la source ; renseigner la date de la source si elle est connue.
3. Charger ou sélectionner l’image dans la bibliothèque Wagtail, puis saisir son texte
   alternatif et, le cas échéant, son crédit. Le modèle refuse une image sans texte
   alternatif.
4. Publier l’article après vérification de la source et des droits d’utilisation du
   média. La liste et le détail sont alors servis par l’API ; aucun contenu n’est
   préchargé par le code ou la migration.

## Recherche unifiée

La page `/[locale]/recherche` interroge en parallèle :

- Wagtail avec `locale`, `search` et `limit=20` ;
- l’API annuaire avec `q`, `page=1` et `page_size=20`.

Les résultats restent groupés par source, sans tri commun ni pagination initiale. Une
erreur de l’une des API rend la recherche indisponible plutôt que de présenter un résultat
partiel comme complet. Les règles d’accès et de publication de l’annuaire sont définies
par son propre contrat DRF.

## Aperçu des brouillons

L’aperçu n’utilise pas la liste publique. Il est servi séparément par
`GET /api/v2/page_preview/` avec `content_type` et `token`. Un jeton manquant est rejeté ;
un jeton valide peut retourner la révision brouillon dans le parcours d’aperçu. Le test
`test_page_preview_api_returns_draft_and_requires_token` vérifie que la version publique
reste publiée tandis que l’aperçu montre le brouillon.

## Validation maintenable

Comme ce contrat n’est pas dans OpenAPI DRF, ses vérifications sont faites par des tests
API Django avec des pages de test :

- `test_published_standard_page_is_available_from_wagtail_api` vérifie une page publique ;
- `test_news_page_children_can_be_listed_for_news` vérifie la sélection des seuls articles directs par `child_of` ;
- `test_news_page_api_exposes_manual_image_and_requires_alt_text` vérifie la rendition, les métadonnées d’image et le texte alternatif requis ;
- `test_regulations_api_orders_before_limiting_by_issue_date` vérifie l’ordre date avant la limite ;
- `test_upcoming_events_are_filtered_and_ordered_before_pagination` vérifie l’exclusion des événements passés et l’ordre avant la limite ;
- `test_upcoming_event_filter_keeps_undated_events_last_and_detail_accessible` vérifie les dates absentes et l’accès aux détails passés ;
- `test_published_regulation_exposes_structured_public_fields` vérifie les champs d’une réglementation ;
- `test_content_page_types_are_registered_with_wagtail_api` vérifie les champs de ressources et d’événements ;
- `test_wagtail_search_respects_locale_and_returns_published_content` vérifie la recherche et la locale ;
- `test_public_pages_api_excludes_unpublished_drafts` vérifie l’exclusion des brouillons ;
- `test_page_preview_api_returns_draft_and_requires_token` vérifie la frontière avec l’aperçu.
- le test de chargement d’une collection vérifie que le client désactive son cache HTTP.

Ces tests ne remplacent pas une validation d’intégration de toutes les pages et permissions
avant lancement. Les fixtures restent exclusivement dans les tests et ne créent pas de
données métier dans les environnements applicatifs.
