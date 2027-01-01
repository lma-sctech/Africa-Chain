# Architecture actuelle et modèle de données — Africa-Chain

**Référence pour audit technique** · état du dépôt et de la base locale observés le
11 décembre 2026.

## 1. Objet et méthode de lecture

Ce document décrit l’architecture **présente dans le code**, ses principaux flux, les
modèles métier et les migrations observés. Il distingue les fonctions implémentées des
orientations encore proposées dans la [ligne directrice produit](../01-produit/ligne-directrice.md)
et les [ADR au statut proposé](../04-decisions/adr/README.md).
Les noms de tables Django/Wagtail peuvent varier avec les versions et les migrations :
les modèles applicatifs et les migrations du dépôt sont la référence pour les tables
métier.

Les éléments de conception comme la veille automatisée, les scores, les newsletters et
les comptes membres ne sont pas décrits comme livrés lorsqu’ils ne sont pas présents dans
le code actuel.

## 2. Synthèse

Le dépôt est un monorepo avec :

- un backend Python/Django qui sert Wagtail, l’API éditoriale Wagtail et une API DRF pour
  l’annuaire ;
- un frontend Next.js/React/TypeScript localisé en français, anglais et arabe ;
- PostgreSQL comme base de données applicative ;
- Redis et un worker Celery prévus et lancés en environnement Docker local ;
- Docker Compose pour le développement local et GitHub Actions pour les vérifications,
  builds et publications d’images sur GHCR.

Le CMS est **headless** : Wagtail gère les pages et les médias ; Next.js rend les pages
publiques. L’annuaire est un domaine Django distinct, basé sur des organisations, leurs
fiches, des pays, une taxonomie et des demandes de revendication.

Le périmètre métier constaté est encore un socle : pages CMS typées, liste/détail et
recherche publique d’annuaire sous feature flag, et demande de revendication authentifiée
sous feature flags. Aucune application de collecte automatisée, de newsletter, de scores
ou de liste d’attente n’apparaît parmi les applications métier actuelles.

## 3. Architecture applicative

```mermaid
flowchart LR
  Visitor[Visiteur / éditeur]
  subgraph Frontend["Frontend — Next.js"]
    Routes[App Router<br/>pages localisées]
    UI[Composants et client API]
    I18n[next-intl<br/>fr / en / ar]
  end
  subgraph Backend["Backend — Django"]
    CMSAdmin[Administration Wagtail<br/>/cms/]
    WagtailAPI[Wagtail API v2<br/>pages publiées + aperçu]
    DRF[DRF API v1<br/>annuaire]
    CMSModels[Modèles CMS]
    DirectoryModels[Modèles annuaire]
    DjangoAuth[Auth / permissions Django]
  end
  PG[(PostgreSQL 16)]
  Redis[(Redis 7)]
  Worker[Celery worker + beat]
  Media[(Stockage média<br/>MEDIA_ROOT en local)]
  Mailpit[Mailpit local]

  Visitor --> Routes
  Visitor --> CMSAdmin
  Routes --> UI
  UI -->|HTTP interne| WagtailAPI
  UI -->|HTTP interne| DRF
  CMSAdmin --> CMSModels
  WagtailAPI --> CMSModels
  DRF --> DirectoryModels
  CMSModels --> PG
  DirectoryModels --> PG
  DjangoAuth --> PG
  CMSModels -->|référence + métadonnées| Media
  Worker -. configuré .-> Redis
  Worker -. tâches métier à confirmer .-> PG
  Backend -. e-mail local configuré .-> Mailpit
```

Le diagramme montre les composants présents dans la configuration. Il ne signifie pas
qu’un pipeline de collecte, une tâche métier Celery, un envoi e-mail de production ou un
stockage objet distant sont déjà implémentés.

### Technologies configurées

| Couche | Implémentation observée |
|---|---|
| Backend | Python 3.12, Django 5.2, Wagtail 7.x, Django REST Framework |
| Schéma DRF | drf-spectacular / OpenAPI ; l’API Wagtail est hors du schéma DRF |
| Frontend | Node 22, Next.js 16 App Router, React 19, TypeScript |
| UI / traduction | Tailwind CSS, next-intl ; routes `/fr`, `/en`, `/ar`, arabe RTL |
| Base | PostgreSQL 16, psycopg ; extensions `unaccent` et `pg_trgm` initialisées |
| Tâches | Celery et django-celery-beat configurés, Redis comme broker |
| Erreurs | Sentry activable par DSN, sans DSN par défaut dans la configuration locale |
| E-mail local | Mailpit, SMTP de développement |

Les plages exactes des dépendances Python figurent dans
[requirements.txt](../../../backend/requirements.txt) et les versions frontend dans
[package.json](../../../frontend/package.json).

## 4. Flux et interfaces

### Pages éditoriales et actualités

1. Un éditeur crée une page dans Wagtail, définit sa locale et la publie.
2. Next.js interroge `/api/v2/pages/` avec le type, le slug ou la locale requis.
3. Le frontend rend les pages publiées. Les brouillons sont servis séparément par
   `/api/v2/page_preview/` avec `content_type` et un jeton d’aperçu.
4. Les images sont gérées par la bibliothèque Wagtail. La base conserve leurs
   métadonnées et leur relation avec la page ; le fichier binaire vit dans le stockage
   média configuré. L’API expose une rendition pour l’affichage.

Les actualités utilisent `NewsPage` sous une page index `StandardPage` par locale. La
création est manuelle ; aucune migration ne peuple d’article. Le contrat détaillé de
l’API est dans [wagtail-headless-contract.md](../03-contrats/api-wagtail-headless.md).

### Annuaire

- `GET /api/v1/directory/organizations/` : liste paginée, recherche et filtres ;
- `GET /api/v1/directory/organizations/{slug}/` : détail d’une fiche publique ;
- `GET /api/v1/directory/countries/` et `/taxonomies/` : filtres disponibles ;
- `POST /api/v1/directory/claims/` : demande de revendication, avec utilisateur
  authentifié. Une organisation doit être vérifiée, publiée et rattachée à un pays actif ;
  une seconde demande en attente par le même utilisateur renvoie `409 Conflict`.

Les routes de compte `POST /api/v1/accounts/register/`, `POST/DELETE /api/v1/accounts/session/` et
`GET/PATCH /api/v1/accounts/me/` couvrent inscription, sessions Django et profil minimal. Les routes
de verification d'adresse, de demande de reinitialisation, de confirmation et de jeton CSRF sont
decrites dans le schema OpenAPI. Le navigateur passe par des Route Handlers same-origin Next.js qui
relaient les cookies et le jeton CSRF vers l'API interne. `PUBLIC_ACCOUNTS_ENABLED` suit `DEBUG` par
defaut : actif en developpement/test, ferme hors debug sauf activation explicite. La politique de
donnees, les consentements optionnels et le prestataire de courrier reel restent a valider avant
mise en service.

La liste publique ne renvoie que les fiches publiées d’organisations vérifiées dans un
pays actif. Les réglages `DIRECTORY_PUBLIC_LISTINGS_ENABLED` et
`DIRECTORY_CLAIMS_ENABLED` sont désactivés par défaut. Les modèles et leur administration
sont dans `backend/apps/directory/`.

### Routes frontend principales

| Route | Rôle |
|---|---|
| `/[locale]` | Accueil et sélections CMS |
| `/[locale]/[slug]` | Détail CMS ou liste paginée d’une rubrique |
| `/[locale]/annuaire` | Liste, recherche et filtres d’organisations |
| `/[locale]/annuaire/[slug]` | Détail d’organisation |
| `/[locale]/recherche` | Recherche regroupant CMS et annuaire |
| `/[locale]/apercu` | Parcours d’aperçu CMS headless |

Les appels CMS du frontend désactivent le cache HTTP (`no-store`) et les pages concernées
sont dynamiques. Une stratégie de cache ou d’invalidation à la publication n’est donc pas
actuellement le mécanisme de fraîcheur.

Les segments des cinq rubriques CMS restent localisés par langue (`actualites/news/الأخبار`,
`reglementation/regulations/التنظيمات`, `ressources/resources/الموارد`,
`glossaire/glossary/المعجم`, `agenda/events/الفعاليات`). Leur conservation a été confirmée
dans l’[ADR 0016](../04-decisions/adr/0016-routes-localisees.md). Les chemins des pages de détail n’ont
pas été migrés par cette décision.

## 5. Structure du dépôt

```text
Africa-Chain/
├── backend/
│   ├── config/                 réglages, URLs, API, Celery, ASGI/WSGI
│   └── apps/
│       ├── core/               migration d’extensions PostgreSQL
│       ├── cms/                modèles de pages Wagtail, migrations et tests
│       └── directory/          modèles, API DRF, admin et tests d’annuaire
├── frontend/
│   ├── app/[locale]/           routes localisées Next.js
│   ├── components/             composants UI, CMS et annuaire
│   ├── lib/                    clients Wagtail/annuaire/recherche
│   ├── messages/               traductions fr/en/ar
│   └── lib/api/                contrat OpenAPI DRF et types générés
├── infra/postgres/             extensions initialisées au démarrage PostgreSQL
+-- Documentations/
|   +-- README.md
|   +-- documentations-actualisées/
|       +-- 00-gouvernance/
|       +-- 01-produit/
|       +-- 02-architecture/
|       +-- 03-contrats/
|       +-- 04-decisions/adr/
|       +-- 05-suivi/
|       +-- 06-referentiels/
|       +-- 07-prototypes/
+-- .github/workflows/      CI and image publication
+-- docker-compose.yml      local development stack
+-- README.md               setup and development guide
```

`apps/core` ne contient pas, à la date d’observation, un modèle d’événements métier :
L’authentification utilise le modèle Django configuré par défaut, complété par
apps.accounts.AccountProfile. Aucun modèle de persona n’est défini ; les parcours restent génériques.

## 6. Modèle relationnel métier

```mermaid
erDiagram
  WAGTAIL_PAGE ||--o| CMS_STANDARD_PAGE : "hérite"
  WAGTAIL_PAGE ||--o| CMS_NEWS_PAGE : "hérite"
  WAGTAIL_PAGE ||--o| CMS_REGULATION_PAGE : "hérite"
  WAGTAIL_PAGE ||--o| CMS_RESOURCE_PAGE : "hérite"
  WAGTAIL_PAGE ||--o| CMS_GLOSSARY_PAGE : "hérite"
  WAGTAIL_PAGE ||--o| CMS_EVENT_PAGE : "hérite"
  WAGTAIL_PAGE ||--o{ WAGTAIL_PAGE : "parent / enfants"
  WAGTAIL_LOCALE ||--o{ WAGTAIL_PAGE : "locale"
  WAGTAIL_IMAGE ||--o{ CMS_NEWS_PAGE : "image optionnelle"

  DIRECTORY_COUNTRY ||--o{ ORGANIZATION : "pays"
  ORGANIZATION ||--o| DIRECTORY_LISTING : "fiche"
  DIRECTORY_TAXONOMY ||--o{ DIRECTORY_TERM : "termes"
  ORGANIZATION }o--o{ DIRECTORY_TERM : "taxons"
  ORGANIZATION ||--o{ DIRECTORY_CLAIM : "revendications"
  AUTH_USER ||--o{ DIRECTORY_CLAIM : "demandeur"
  AUTH_USER o|--o{ DIRECTORY_CLAIM : "examinateur"
```

Wagtail utilise l’héritage multi-table : chaque sous-type de page possède une ligne liée
à `wagtailcore_page` par une clé primaire/étrangère `page_ptr_id`. La table de base gère
notamment le titre, le slug, l’arbre de pages, la locale, l’état de publication et les
dates. Les révisions et les workflows sont gérés par Wagtail. Les noms physiques sont
généralement préfixés par l’application (`cms_...`, `directory_...`).

### Modèles CMS

Les champs ci-dessous sont les champs métier du sous-type ; ils s’ajoutent aux champs
communs de Wagtail `Page`.

| Modèle | Champs métier | Contraintes et usage |
|---|---|---|
| `StandardPage` | `intro` (texte, facultatif) | Page éditoriale générique et parent/index de rubrique. |
| `NewsPage` | `intro` (résumé), `body` (texte), `source_name`, `source_url`, `issue_date` (facultative), `cover_image` (FK image facultative), `cover_image_alt`, `cover_image_credit` | Enfant autorisé de `StandardPage`. Si image présente, `cover_image_alt` obligatoire à la validation du modèle. |
| `RegulationPage` | `intro`, `source_name`, `source_url`, `issue_date` (facultative) | Champs de provenance exposés dans l’API ; ordre date avec dates nulles en dernier. |
| `ResourcePage` | `intro`, `resource_type`, `resource_url` (facultative) | `resource_type` : `guide`, `template`, `report`. |
| `GlossaryPage` | `intro`, `definition` | Définition textuelle requise. |
| `EventPage` | `intro`, `starts_at`, `ends_at`, `location`, `registration_url` | Dates, lieu et lien facultatifs. |

Le corps des actualités est un champ texte simple, non un bloc HTML riche. La
bibliothèque d’images Wagtail détient le fichier ; la relation `cover_image` en base
référence l’image. `fill-1200x675` est la rendition actuellement demandée par l’API.
En développement, Django sert `MEDIA_URL` seulement quand `DEBUG` est actif. Le stockage
objet de production envisagé dans des documents de conception n’est pas configuré dans
le code consulté.

### Modèles d’annuaire

| Modèle | Champs notables | Relations / contraintes |
|---|---|---|
| `DirectoryCountry` | `code`, `label_fr`, `label_en`, `label_ar`, `is_active` | `code` unique, deux lettres majuscules. |
| `DirectoryTaxonomy` | `slug`, libellés fr/en/ar, `is_active`, `sort_order` | `slug` unique. |
| `DirectoryTerm` | `taxonomy`, `slug`, libellés fr/en/ar, `is_active`, `sort_order` | FK taxonomie ; unicité `(taxonomy, slug)`. |
| `Organization` | `legal_name`, `slug`, `display_name`, `city`, `website`, `description`, provenance, `verification_status`, timestamps | FK pays `PROTECT`; relation plusieurs-à-plusieurs avec les termes. `slug` unique. |
| `DirectoryListing` | `public_description`, `status`, `published_at`, `updated_at` | One-to-one organisation ; statut `draft`, `published`, `withdrawn`. Validation applicative : publication uniquement après vérification de l’organisation. |
| `DirectoryClaim` | `evidence_url`, `message`, `status`, `review_notes`, `created_at`, `decided_at` | FK organisation, demandeur et examinateur ; un seul claim `pending` par couple demandeur/organisation via contrainte conditionnelle. |

Les suppressions sont encadrées par les règles Django suivantes : suppression d’un pays
référencé interdite (`PROTECT`) ; suppression d’une organisation supprime sa fiche et ses
claims (`CASCADE`) ; suppression d’un utilisateur supprime ses claims (`CASCADE`) ;
suppression d’un examinateur met `reviewed_by` à nul (`SET_NULL`). La taxonomie et ses
termes sont liés par cascade ; l’association organisation-terme utilise une table
d’association Many-to-Many gérée par Django.

### Tables gérées par les dépendances

La base comprend également des tables d’infrastructure créées par Django, Wagtail et
Celery Beat : comptes/groupes/permissions et sessions Django, sites et content types,
journal d’administration, arbre et révisions des pages Wagtail, langues, images et
renditions, documents, commentaires/workflows, ainsi que configuration des tâches
périodiques. Ces tables ne constituent pas des modèles métier Africa-Chain propres ; leur
schéma exact suit les migrations des versions installées.

## 7. Instantané historique de la base locale (10 décembre 2026)

Les nombres ci-dessous décrivent uniquement l’observation du 10 décembre 2026. Ils ne représentent pas nécessairement l’état actuel ; l’audit du 11 décembre 2026 relève notamment le taxon `MA` actif (voir [le rapport d’audit du plan](../05-suivi/audit-plan-continuite-2026-12-11.md)). À cette date, `showmigrations` confirmait les migrations CMS

À la vérification du 10 décembre 2026, `showmigrations` confirme les migrations CMS
`0001` à `0005` et `directory.0001_initial` appliquées. La migration
`0005_newspage` est donc appliquée dans cette base locale.

| Enregistrements métier | Nombre observé |
|---|---:|
| Pages `NewsPage` | 0 |
| Pages `StandardPage` | 2 |
| Pages réglementation, ressources, glossaire, événement | 0 |
| Organisations | 0 |
| Pays, taxonomies, termes | 0 |
| Fiches d’annuaire, demandes de revendication | 0 |
| Utilisateurs Django | 2 |

Ces nombres décrivent **uniquement la base locale observée** et peuvent évoluer. Les
fixtures des tests ne sont pas des données applicatives de production. Le démarrage
Compose local exécute les migrations et une commande `bootstrap_demo_page`, qui crée une
page `StandardPage` de démonstration uniquement en mode `DEBUG` si elle n’existe pas ;
elle ne crée aucune actualité. Aucun seed d’annuaire n’est configuré.

## 8. Configuration, déploiement et exploitation

### Développement local

`docker compose up --build` démarre PostgreSQL, Redis, backend Django, worker Celery,
frontend Next.js et Mailpit. Les données PostgreSQL, `node_modules` et le cache Next.js
sont placés dans des volumes Docker. Les variables locales par défaut du Compose ne
doivent pas être réutilisées en production.

### Images et CI

- L’image backend de production lance Gunicorn en utilisateur non-root ; les migrations
  doivent être exécutées par l’étape de déploiement, et non au démarrage du conteneur.
- L’image frontend de production utilise la sortie Next.js `standalone` et l’utilisateur
  non-root `node`.
- La CI GitHub Actions vérifie Ruff, mypy, les migrations, pytest, lint/typecheck/tests
  frontend, build, cohérence OpenAPI/types générés et audits de dépendances.
- Après push sur `main`, le workflow publie les images backend et frontend sur GHCR.
  Aucun déploiement vers un hébergeur de production n’est défini par ce workflow.

### Points de configuration importants

- `DATABASE_URL`, `DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOSTS` et les URLs publiques
  doivent être fournis/configurés pour l’environnement.
- `DEBUG` autorise en local le service des médias par Django ; en production, une
  stratégie de stockage et de distribution média doit être définie.
- Le backend configure Sentry uniquement si `SENTRY_DSN` est défini ; le frontend reçoit
  `NEXT_PUBLIC_SENTRY_DSN`.
- Redis est configuré en broker et backend de résultats Celery. La présence d’un worker
  ne prouve pas l’existence de tâches métier de collecte.
- Les extensions PostgreSQL `unaccent` et `pg_trgm` sont initialisées par
  `infra/postgres/init.sql` et par la migration `core.0001`.

## 9. Fonctionnalités présentes et limites visibles

### Présentes dans le code observé

- Wagtail avec pages structurées, gestion de publication, aperçu headless et médias ;
- routes frontend localisées, contenu CMS dynamique et interface de recherche ;
- API annuaire avec filtres, pagination, statut de publication/vérification et
  revendication authentifiée ;
- gestion Wagtail et Django via leurs interfaces d’administration ;
- base PostgreSQL, configuration de Redis/Celery, contrôles CI et conteneurs de production.

### À ne pas confondre avec l’architecture cible historique

Les applications/modèles de registre de sources, collecte RSS/HTML/PDF, déduplication,
versions d’articles collectés, sujets, scores, consentements, profils/personas,
newsletter, analytics métier et liste d’attente ne sont pas visibles dans les modules
actuels `backend/apps/`. Les tâches planifiées Celery, l’assistance IA, les intégrations
avec un prestataire d’e-mail et le stockage objet sont des intentions de conception, pas
des services métier démontrés par l’implémentation actuelle. Plus précisément, le
`docker-compose.yml` observé ne déclare pas MinIO, Plausible n’est pas configuré dans le
frontend, et `newsletter/providers.py` ainsi que le composant `FicheProvenance` ne sont
pas présents dans le code applicatif. Ces éléments figurant parmi les cibles de l’ADR
0015 restent donc à réaliser.

## 10. Checklist de vérification pour l’audit

1. **Dépendances et chaîne d’approvisionnement** : examiner les rapports CI npm/Python,
   les versions verrouillées et le contenu des images publiées.
2. **Authentification/autorisation** : tester les rôles Wagtail, accès admin, politique
   de mot de passe, CSRF/cookies et le cycle de vie des demandes de revendication.
3. **API** : contrôler les permissions, limites de débit, validation, exposition des
   champs, pagination et erreurs des API DRF et Wagtail.
4. **Médias** : tester type MIME, taille, droits d’accès, URL publique, stockage,
   sauvegarde et suppression des images ainsi que l’accessibilité des renditions en
   préproduction/production.
5. **Base et migrations** : confirmer sauvegarde/restauration, chiffrement, accès réseau,
   rôles DB, stratégie de migration et cohérence entre schéma déployé et images.
6. **Données personnelles et conformité** : vérifier les utilisateurs Django, claims,
   logs, durées de conservation, consentement et transferts aux prestataires avant
   ouverture de fonctions qui les exigent.
7. **Production** : examiner secrets, TLS, `DEBUG=False`, domaines autorisés, cookies,
   en-têtes HTTP, monitoring, alertes et plan de reprise.
8. **Qualité produit** : compléter les tests end-to-end, accessibilité et revue visuelle
   des parcours réels avant lancement.

Cette checklist indique des axes à auditer ; elle ne prétend pas conclure sur leur niveau
de conformité ou leur sécurité.

## 11. Sources principales dans le dépôt

- [Backend Django — configuration](../../../backend/config/settings.py)
- [Routes backend et API](../../../backend/config/urls.py)
- [API DRF](../../../backend/config/api.py)
- [Modèles CMS](../../../backend/apps/cms/models.py)
- [Modèles annuaire](../../../backend/apps/directory/models.py)
- [Migration CMS `NewsPage`](../../../backend/apps/cms/migrations/0005_newspage.py)
- [Migration initiale annuaire](../../../backend/apps/directory/migrations/0001_initial.py)
- [Client Wagtail frontend](../../../frontend/lib/wagtail.ts)
- [Client annuaire frontend](../../../frontend/lib/directory.ts)
- [Docker Compose](../../../docker-compose.yml)
- [CI GitHub Actions](../../../.github/workflows/ci.yml)
- [Contrat API Wagtail](../03-contrats/api-wagtail-headless.md)
- [Décisions d’architecture](../04-decisions/adr/README.md)
