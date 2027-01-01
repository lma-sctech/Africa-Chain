# 01 — État des lieux Africa-Chain

**Statut : actuel / vérifié dans le dépôt** · Observé le 17 décembre 2026 sur **step2/access-hardening** (**f319a10**). Les versions ci-dessous sont les contraintes déclarées par le dépôt ; elles ne certifient pas les versions d’un déploiement.

L’image backend n’a pas pu être interrogée pendant cette revue : le daemon Docker local était indisponible. Les versions Python sont donc rapportées comme plages de dépendances du dépôt, pas comme version réellement installée dans un conteneur ou en production.

## 1. Architecture observée

Africa-Chain est un monorepo avec backend Django/Wagtail/DRF, frontend Next.js, PostgreSQL et services locaux Redis/Celery/Mailpit. Le CMS est headless : Wagtail porte les pages, révisions et médias ; Next.js fournit l’affichage public.

| Élément | Constat vérifiable |
| --- | --- |
| Backend | Python 3.12 dans le Dockerfile ; contraintes Django 5.2.x, Wagtail 7.4.x, DRF 3.16.x, drf-spectacular 0.28.x dans requirements.txt. |
| Frontend | Node 22 dans son Dockerfile ; Next.js 16.5.1, React 19.1.1, TypeScript 5.9.3 et next-intl 4.16.2 dans package.json/lockfile. Locales UI fr/en/ar. |
| Données | PostgreSQL via DATABASE_URL, défaut africa_chain; Compose local utilise postgres:16-alpine. Les migrations Django/Wagtail portent les schémas. |
| Tâches | Celery et django-celery-beat sont configurés, Redis sert de broker et un worker local est déclaré. Aucune tâche d’import SC-Hub ou de collecte n’est présente. |
| Courriels / erreurs | Mailpit est le SMTP de développement Compose. Sentry est conditionné par SENTRY_DSN; la configuration observée met send_default_pii=False. |
| Médias | Wagtail Images/Documents sont installés. MEDIA_ROOT pointe vers backend/media; le stockage de production et sa politique de persistance ne sont pas définis dans les Dockerfiles. |
| Déploiement | Docker Compose est orienté développement. Les images prod backend/frontend existent ; le Dockerfile backend précise que les migrations sont exécutées séparément. Aucun déploiement effectif ni proxy/API gateway n’est décrit par ces seuls fichiers. |
| Feature flags | DIRECTORY_PUBLIC_LISTINGS_ENABLED et DIRECTORY_CLAIMS_ENABLED sont False par défaut; PUBLIC_ACCOUNTS_ENABLED vaut DEBUG par défaut. Compose local force les comptes publics à true et garde l’annuaire/les revendications à false. Aucun état de flags de production n’a été audité. |

Sources : [settings](../../../../backend/config/settings.py), [requirements](../../../../backend/requirements.txt), [package.json](../../../../frontend/package.json), [Docker Compose](../../../../docker-compose.yml), [Dockerfiles backend](../../../../backend/Dockerfile) et [frontend](../../../../frontend/Dockerfile), [architecture existante](../../02-architecture/architecture-et-donnees.md).

### Applications Django

INSTALLED_APPS comprend apps.core, apps.cms, apps.directory, apps.taxonomy et apps.accounts, en plus de Django, Wagtail, DRF, Celery Beat et des extensions associées. Aucun apps.integrations, importeur ou connecteur SC-Hub n’est présent. La base SC-Hub-1 est hors de ce dépôt ; aucun accès direct entre ses tables et PostgreSQL Africa-Chain n’est prévu ou détecté.

### Authentification et permissions

- Les comptes membres utilisent les sessions Django. L’inscription crée un compte inactif et non vérifié ; la vérification par jeton active le compte. Les vues compte sont dans apps/accounts/api_views.py et leurs routes dans apps/accounts/api_urls.py.
- Les vues DRF sans classe d’authentification explicite héritent des mécanismes par défaut du runtime DRF. La configuration du dépôt ne définit pas de client credentials, OAuth2, JWT de service ou authentification HMAC.
- Les revendications annuaire exigent un membre actif avec profil et adresse vérifiée lorsque les feature flags sont activés. Le GET d’historique est filtré par claimant=request.user. Cela concerne les membres, pas l’identité de SC-Hub.
- La séparation Wagtail / revue annuaire est provisionnée par configure_access_roles et testée ; Compose local appelle cette commande après migration. Une installation de production doit exécuter le provisionnement et affecter les groupes au personnel. Aucun rôle d’intégration machine n’existe.
- CSRF protège les opérations de session basées sur cookies ; une revendication effectuée depuis le navigateur demande un jeton CSRF.

Sources : [comptes](../../../../backend/apps/accounts/api_views.py), [permissions membre](../../../../backend/apps/accounts/permissions.py), [rôles CMS](../../../../backend/apps/cms/access_roles.py), [provisionnement](../../../../backend/apps/cms/management/commands/configure_access_roles.py), [configuration DRF](../../../../backend/config/settings.py).

## 2. Modèle commun des pages Wagtail

Les six types ci-dessous héritent de wagtail.models.Page et HeadlessMixin, directement ou via les mixins de classification. La clé primaire provient de Page (page_ptr est le parent-link OneToOne). Wagtail fournit titre, slug, arbre/parent, locale, révisions et états de publication. Les propriétés meta de l’API ne sont pas des champs métier de NewsPage.

Les langues CMS configurées sont fr, en, ar via WAGTAIL_CONTENT_LANGUAGES ; la migration cms.0004_supported_locales crée les lignes de locale. Chaque page possède une locale Wagtail et une translation_key partagée entre ses traductions, pas des colonnes trilingues pour son contenu. Les taxonomies portent elles-mêmes des libellés fr/en/ar.

Les champs propres ci-dessous sont requis au niveau du modèle lorsque blank/null ne sont pas indiqués; ils peuvent être vides/absents lorsque blank=True ou null=True. Ils sont édités dans Wagtail et les APIField les exposent explicitement. Une validation de formulaire Wagtail n’est pas nécessairement une contrainte SQL.

| Type | Champs propres, type et présence | Relations/classification | Validation et restriction |
| --- | --- | --- | --- |
| **StandardPage** | intro : TextField, vide autorisé. | Aucune classification propre. | Aucun champ de corps d’article. Sert notamment de page index localisée des actualités. |
| **NewsPage** | intro : TextField requis; body : TextField requis; source_name : CharField(255) requis; source_url : URLField requis; issue_date : DateField nullable/vide; cover_image_alt : CharField(255) vide; cover_image_credit : CharField(255) vide. | cover_image : FK nullable/vide vers le modèle Image configuré, SET_NULL, sans relation inverse; thèmes, secteurs, modes, pays, personas en M2M parentale. | clean() exige un texte alternatif non vide si une image est liée. parent_page_types autorise StandardPage. Pas d’identifiant source ou import externe. |
| **RegulationPage** | intro : TextField vide; source_name : CharField(255) requis; source_url : URLField requis; issue_date : DateField nullable/vide. | Thèmes, secteurs, modes, pays, personas en M2M parentale. | Aucune validation métier additionnelle observée sur source/dates; aucun champ de texte intégral séparé de intro. |
| **ResourcePage** | intro : TextField vide; resource_type : CharField(20) requis, choix guide/template/report; resource_url : URLField vide autorisé. | Thèmes, secteurs, modes, pays, personas en M2M parentale. | resource_url est une URL, pas un upload ni un Document Wagtail lié. |
| **GlossaryPage** | intro : TextField vide; definition : TextField requis. | Thèmes en M2M parentale uniquement. | Pas de champ source, date ou relation d’import dédiée. |
| **EventPage** | intro : TextField vide; starts_at, ends_at : DateTimeField nullable/vides; location : CharField(255) vide; registration_url : URLField vide. | Thèmes, secteurs, modes, pays, personas en M2M parentale. | Pas de validation ends_at >= starts_at observée. |

Les catégories de ClassifiedPageMixin sont des ParentalManyToManyField vers taxonomy.Taxon avec limit_choices_to par type. Ces limites guident les choix d’édition mais ne sont pas des contraintes relationnelles SQL. GlossaryPage n’a que le mixin thème. Aucun de ces modèles ne possède d’identifiant intersystème, URL canonique, auteur, éditeur, rubrique source, version, empreinte ou job SC-Hub.

### Médias et workflow

NewsPage possède une relation vers une image Wagtail et expose une rendition fill-1200x675, son alt et son crédit. Aucun type ne porte de relation à wagtaildocs.Document; ResourcePage.resource_url reste une URL externe. Le fait que l’application Wagtail Documents soit installée ne constitue pas une capacité d’import ou d’attachement exposée aux modèles.

Les pages suivent les révisions et états live/draft de Wagtail. Le code contient un workflow éditorial de groupe avec blocage de l’auto-approbation et commande de provisionnement au niveau racine du site. L’API publique Wagtail est en lecture seule pour les pages; revue et publication s’effectuent dans le back-office. Le workflow configuré en base dépend de l’exécution de la commande dans l’environnement concerné.

Source principale : [models.py](../../../../backend/apps/cms/models.py), migrations CMS 0001 à 0007 sous [cms/migrations](../../../../backend/apps/cms/migrations/).

## 3. API réellement présentes

### DRF — /api/v1/

| Route | Méthodes constatées | Accès et comportement | Limites |
| --- | --- | --- | --- |
| /accounts/csrf/ | GET | Émet le jeton CSRF si les comptes sont activés. | Pas de rôle service. |
| /accounts/register/ | POST | Inscription publique sous PUBLIC_ACCOUNTS_ENABLED, CSRF et limitation de débit; compte inactif jusqu’à vérification. | Aucun endpoint import. |
| /accounts/session/ | POST, DELETE | Création/suppression session; login exige adresse vérifiée. POST limité; CSRF. | Compte membre interactif. |
| /accounts/me/ | GET, PATCH | Profil du compte connecté; staff/superuser masqués. | Pas de données entreprise. |
| /accounts/verification/send/, /confirm/ | POST | Réenvoi protégé contre l’énumération et confirmation de jeton. | Adresse unique par profil; procédure de compte. |
| /accounts/password-reset/, /confirm/ | POST | Demande avec réponse uniforme et confirmation à jeton. | Pas un flux d’intégration. |
| /directory/organizations/, /{slug}/ | GET | Liste paginée/recherche/filtres et détail; données filtrées publiées, organisation vérifiée et pays actif si le flag annuaire est ouvert. | Le routeur n’inclut que List/Retrieve; aucun POST/PATCH de fiche. |
| /directory/countries/, /taxonomies/ | GET | Options visibles liées aux fiches publiques quand le flag annuaire est actif. | Pas de mutation publique. |
| /directory/claims/ | GET, POST | GET historique du membre connecté; POST revendication d’une organisation publiée/vérifiée/pays actif, profil et e-mail vérifiés; 409 si demande pendante identique, 503 si flags fermés. | Ne crée pas de fiche, ne propose pas de modification, ne donne aucun droit d’édition au membre. |
| /taxonomy/kinds/, /taxa/ | GET | Taxonomies actives; filtres kind, active, locale, Accept-Language; pagination des taxa. | Lecture publique, aucune API de mutation. |

Les routes et vues sont dans backend/config/urls.py et les api_urls.py des applications concernées. DRF publie /api/schema/; frontend/lib/api/openapi.yml et schema.d.ts sont des artefacts générés.

### Sérialiseurs et comportement d’authentification DRF

| Domaine | Sérialiseurs utilisés | Authentification / permission effective observée |
| --- | --- | --- |
| Comptes | CsrfTokenSerializer, RegistrationSerializer, LoginSerializer, AccountProfileSerializer, EmailSerializer, EmailVerificationConfirmSerializer, PasswordResetConfirmSerializer | Inscription/vérification/reset déclarent AllowAny et retirent les classes d’auth DRF quand nécessaire; CSRF protège les écritures session et throttles scoped protègent inscription/login/e-mail. Profil utilise IsAuthenticated et masque staff/superuser. |
| Annuaire public | DirectoryListingSerializer, DirectoryCountrySerializer, DirectoryTaxonomySerializer | AllowAny; le flag ferme les données de listings/options. Le routeur expose uniquement ListModelMixin/RetrieveModelMixin. |
| Revendications | DirectoryClaimCreateSerializer pour POST, DirectoryClaimSerializer et DirectoryClaimListResponseSerializer pour GET | Permission membre spécifique, e-mail vérifié et flags pour POST; GET restreint au compte connecté lorsque ouvert. Les notes internes ne figurent pas dans le serializer de membre. |
| Taxonomie | TaxonKindSerializer, TaxonSerializer | AllowAny; listes actives, sans écriture. Locale lue de locale ou Accept-Language. |

Les vues qui n’assignent pas explicitement authentication_classes dépendent du réglage par défaut de DRF (SessionAuthentication et BasicAuthentication dans la configuration standard de DRF); le dépôt ne choisit pas un authentificateur machine. Aucun throttle global n’est configuré pour les listings annuaire, taxonomy ou revendications. Les limites présentes sont les trois rates nommés account_register, account_login et account_email dans settings.py. Ne pas extrapoler la protection de compte à la future intégration.

### Wagtail — /api/v2/

- GET /api/v2/pages/ expose la liste/le détail de pages live, avec recherche, locale, type, slug, fields, limit/offset, child_of, filtres taxonomy (theme, sector, mode, country, audience) et tris spécialisés par dates. Aucun endpoint d’écriture/import n’est ajouté par PublicPagesAPIViewSet.
- GET /api/v2/page_preview/?content_type=…&token=… utilise un jeton PagePreview; ce jeton est une capacité de prévisualisation, pas un justificatif SC-Hub.
- L’API Wagtail est exclue du schéma DRF par config.openapi.exclude_wagtail_routes; son contrat frontend est décrit dans [api-wagtail-headless.md](../../03-contrats/api-wagtail-headless.md).
- L’API sérialise les taxons de page par kind, slug, code et label localisé; Page garde ses métadonnées d’identification Wagtail. Aucun identifiant SC-Hub ou champ de provenance externe n’est exposé.

### Import et événements

**Aucun** endpoint d’import article, upload interservice, statut d’intégration, retrait source, callback/webhook ou historique de jobs SC-Hub n’est présent. Les routes liste/détail de l’annuaire ne sont pas une API de collecte d’articles. La présence de Celery, Redis, Wagtail Documents ou d’un OpenAPI ne crée pas ces fonctions.

## 4. Taxonomies et classification

TaxonKind possède code, libellés fr/en/ar, is_active et sort_order. Taxon possède kind, slug, code, libellés fr/en/ar, parent nullable, actif, ordre et timestamps. Contraintes DB : unicité (kind, slug) et unicité conditionnelle (kind, code) si code non vide; FK kind et parent en PROTECT; index par type/actif/ordre. clean() vérifie le format 2 lettres majuscules prévu pour un code pays, la cohérence du type du parent et l’absence de cycle dans la hiérarchie; il ne vérifie pas l’appartenance à une liste officielle ISO et ces validations Python ne sont pas toutes des contraintes SQL.

La migration taxonomy.0002_seed_taxon_kinds ne précrée que les types : theme, sector, mode, country, region, route, actor_type, persona. La migration de bascule de l’annuaire crée le taxon MA si absent et migre les anciennes catégories/pays déjà présents; les autres termes sont administrables. Le dépôt ne fournit pas de liste métier complète et vérifiée de tous les termes. L’état des données d’une base particulière n’est pas affirmé ici.

| Domaine métier envisagé | Taxonomie actuelle exploitable | Constat / limite |
| --- | --- | --- |
| Transport, logistique, supply chain | sector, theme, mode, éventuellement route | Les types existent; les valeurs métier et leur couverture ne sont pas garanties. route n’est pas un champ spécial des pages. |
| Douane, commerce international, réglementation | theme, sector, country, region | RegulationPage partage les classifications mais possède seulement nom/URL de source, date et intro. Aucun taxon obligatoire ni glossaire juridique lié. |
| Industrie, technologies, innovation | sector, theme | Pas de taxonomie dédiée technologie; classer dans les catégories existantes après validation. |
| Formation et emploi | theme, sector, persona | Pas de modèle Emploi/Formation distinct; EventPage/ResourcePage ne doivent pas être détournées sans règle éditoriale. |
| Marchés publics | theme, sector, country | Pas de modèle d’appel d’offres identifié; ne pas le classer comme RegulationPage par défaut. |
| Institutions et organismes | actor_type, sector, country | La taxonomie annuaire peut classer des organisations; elle ne fournit pas une relation auteur/éditeur d’un article CMS. |

Sources : [Taxon](../../../../backend/apps/taxonomy/models.py), [types initiaux](../../../../backend/apps/taxonomy/migrations/0002_seed_taxon_kinds.py), [mixins CMS](../../../../backend/apps/cms/models.py), [migration annuaire](../../../../backend/apps/directory/migrations/0003_copy_legacy_taxonomies.py).

### Annuaire distinct du contenu éditorial

Organization représente une entité d’annuaire : nom légal, slug, nom public, ville, pays Taxon, site web, description, taxons, source et date de collecte, état de vérification et timestamps. DirectoryListing est une relation OneToOne portant description publique et statuts draft/published/withdrawn; la publication appelle full_clean et exige une organisation vérifiée. DirectoryClaim appartient à un user et une organisation, contient evidence_url/message, état, notes de revue privée et timestamps. La contrainte DB n’autorise qu’une demande pending par paire claimant/organization; plusieurs utilisateurs peuvent demander la même organisation. Aucun de ces modèles n’est un conteneur d’articles ni ne relie un éditeur/article CMS à une organisation.

La route de revendication n’octroie pas au membre de modifier ou publier l’organisation. Les fiches publiques sont en lecture seule via API; l’administration de l’annuaire est séparée de Wagtail. Sources : [directory/models.py](../../../../backend/apps/directory/models.py), [API annuaire](../../../../backend/apps/directory/api_views.py), [admin annuaire](../../../../backend/apps/directory/admin.py).
