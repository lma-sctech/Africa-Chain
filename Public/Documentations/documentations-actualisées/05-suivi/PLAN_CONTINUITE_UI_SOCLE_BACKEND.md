# Africa-Chain — Plan directeur de la suite du développement

**Statut :** plan actif unique pour achever le périmètre V1.0
**Mode de suivi :** étapes ordonnées par dépendances, sans dates ni échéances
**Références :** la ligne directrice produit et les décisions ADR acceptées définissent le cadrage ; l’architecture décrit le code observé ; ce plan suit l’exécution et son état vérifiable. Les ADR proposés et les documents archivés ne valent pas décisions courantes.
**Dernier audit de complétude :** [résultat du 11 décembre 2026](audit-plan-continuite-2026-12-11.md).

Ce plan remplace le suivi limité à l’UI et au socle backend. Il couvre la consolidation du travail déjà présent dans le dépôt, la réalisation des parcours V1.0, les fonctions différées, puis la préparation au lancement. Les plans redondants remplacés ont été supprimés après audit ; les décisions utiles et les preuves datées sont conservées dans ce corpus.

## 1. Cap et règles non négociables

### Objectif

Livrer progressivement le noyau V1.0 d’Africa-Chain : un hub d’information logistique éditorial, sourcé, multilingue et utile aux professionnels, avec un annuaire préparé et alimenté seulement lorsque cela est autorisé. Le périmètre fonctionnel de référence comprend HUB-01, HUB-03, HUB-05, HUB-07, HUB-08, HUB-12, HUB-13, HUB-14, HUB-16 et HUB-17.

La priorité confirmée est de **terminer les parcours UI et leur socle CMS/API avant d’engager la collecte et la qualification réelles**. Le plan comprend les travaux différés pour rendre visible leur place dans la V1.0, mais leur ordre ne vaut pas autorisation de les commencer.

### Règles d’exécution

- Aucun calendrier ou deadline n’est fixé dans ce plan. L’ordre est dicté par les dépendances, les décisions et les critères de sortie.
- Ne pas inventer de contenu, d’organisation, de pays actif, de statistique, de résultat de collecte ou de succès d’envoi.
- Aucune collecte réelle, conservation ou publication de contenu tiers avant autorisation documentée et validation juridique applicable. En attendant, seuls des contenus éditoriaux saisis et validés, et des fixtures isolées de test, sont permis.
- Aucune valeur métier provisoire enfouie dans le code. Les données relèvent de la base/CMS, les paramètres d’exploitation de l’environnement/configuration, et les textes d’interface des catalogues i18n. Toute dette existante est inscrite dans le registre §3.3 et corrigée dans le lot concerné.
- Les tables métier de l’annuaire restent sans données réelles tant que l’alimentation n’est pas autorisée. Une migration crée le schéma, pas un jeu de données.
- Français, anglais et arabe sont retenus comme langues produit visées au lancement. L’arabe doit fonctionner en RTL ; les traductions et leur qualité restent à vérifier avant publication.
- Une décision provisoire n’est jamais présentée comme décision juridique ou produit finale. Toute décision ayant un effet métier est consignée et revue par le responsable compétent.
- Chaque lot est livré dans une branche/PR distincte selon l’ADR 0015. Revue, fusion, ouverture publique et Go de lancement restent des décisions humaines.
- Les cases ne sont cochées qu’avec une preuve portant sur le travail candidat concerné. Les tests locaux ne remplacent ni la CI, ni la revue visuelle, ni les approbations humaines.

## 2. Arbitrages de cadrage et décisions ouvertes

### 2.1 Cadrage confirmé pour organiser le travail

| Sujet | Cadrage retenu | Limite / action |
|---|---|---|
| Horizon du plan | Couvrir la suite complète de la V1.0 jusqu’à sa préparation au lancement. | Ce n’est ni une autorisation de lancer le produit, ni un engagement de calendrier. |
| Marché Q-01 | Le Maroc reste une hypothèse provisoire. Écart constaté : le taxon `MA` est actuellement actif et exposé par l’API taxonomie. | Arbitrer la décision, puis aligner la donnée, la migration, l’API et la documentation avant toute activation ou publication ciblée. |
| Langues Q-18 | Français, anglais et arabe visés pour le lancement. | Prévoir les trois locales ; vérifier traduction de l’interface et contenu CMS dans chacune. Une locale sans traduction ne doit pas recevoir un contenu présenté à tort comme traduit. |
| Personas Q-03/Q-04 | Décision de garder les parcours génériques et de différer la définition de P8/P7. | Q-03 n’est pas close : le référentiel demande 2 ou 3 personas prioritaires. Pas de personnalisation, segmentation ou promesse de parcours par persona avant clarification. |
| Collecte et qualification | Reportées jusqu’à l’achèvement/validation des parcours UI/API et à une autorisation expresse. | Toute étape de collecte réelle dépend également de Q-07, des sources autorisées et des avis nécessaires. |
| Annuaire | Construire les modèles et interfaces sans précharger de données métier. | Publication et revendications demeurent contrôlées par les paramètres de fermeture existants. |
| Données codées en dur | Aucune nouvelle donnée métier codée en dur ; valeurs provisoires dynamiques uniquement. | Inventaire et dette existante suivis au §3.3, sans réécrire les migrations historiques. |

### 2.2 Décisions qui restent des portes de validation

Ces décisions ne doivent pas être devinées par l’implémentation. Le plan peut avancer sur les composants configurables et les états vides, mais les fonctions dépendantes restent fermées jusqu’à décision et preuve.

| Décision | État observé | Bloque ou conditionne |
|---|---|---|
| Q-01 — marché | Maroc provisoire accepté comme hypothèse de travail, non comme marché final. | Activation du marché, pays affichés, collecte ou publication ciblée. |
| Q-03/Q-04 — personas | Définition différée par décision du porteur ; P8 reste à définir, P7 à confirmer et le choix de 2–3 profils manque. | Aucun blocage pour les parcours génériques ; profils, personnalisation, segmentation newsletter et décisions d’acquisition restent bloqués. |
| Q-07 — réutilisation et publication des contenus tiers | Ouvert ; avis juridique nécessaire. | Toute collecte, copie, conservation, extrait ou publication de contenu tiers. |
| Q-02 — capacité et cadence éditoriales | Ouvert ; hypothèse hebdomadaire dans l’ADR 0015, non confirmée. | Cadence annoncée, production/réalisation de newsletter et engagement éditorial. |
| Q-05/Q-19 — financement, équipe et capacité | Ouverts. | Engagement de ressources, choix d’exploitation et approbation du lancement. |
| Q-08 — seuils de pilotage | Aucun seuil accepté. | Interprétation des indicateurs et toute porte de décision liée à des cibles. Ne pas inventer de seuil. |
| Q-21 — nom, marque et domaine | Africa-Chain est retenu comme nom du projet et du dépôt. | Nom du domaine, disponibilité juridique de la marque et validation de l’identité visuelle restent à confirmer. |
| T-04 — hébergement et transferts | ADR 0010 proposé ; avis juridique attendu. | Préproduction contenant des données personnelles et lancement public. |
| T-05 — mesure d’audience | ADR 0011 proposé ; outil non choisi. | Activation d’un outil tiers. La mesure demeure désactivée tant que domaine, configuration et avis ne sont pas validés. |
| T-06 — prestataire e-mail | ADR 0012 proposé ; aucun prestataire retenu. | E-mails externes et newsletter réels. Mailpit reste réservé au développement. |
| T-07 — IA | Recommandation ADR 0013 : aucune IA en V1.0. | Toute utilisation d’IA, même interne, attend une décision formelle et l’examen juridique requis. |
| T-08 — score public | Recommandation ADR 0014 : provenance sans score numérique public. | Tout affichage public de score attend une décision formelle ; par défaut aucun score chiffré n’est montré. |
| Politique de données personnelles | À établir et faire valider par les personnes compétentes. | Comptes, consentements, conservation, export/suppression, mesure, newsletter et collecte. |

### 2.3 Arbitrages confirmés pour organiser l’exécution (10 décembre 2026)

- **Marché :** le Maroc reste provisoire ; Q-01 n’est pas confirmé. L’audit du 11 décembre constate toutefois `MA` actif dans la taxonomie et visible par l’API. Résoudre cet écart avant de décrire le comportement comme conforme ou d’activer un marché.
- **Personas :** différer P8/P7 et conserver des parcours génériques. La personnalisation reste hors périmètre tant que Q-03/Q-04 ne sont pas résolues.
- **Recherche :** conserver l’affichage groupé CMS/annuaire, l’ordre fourni par chaque source, 20 résultats maximum par source et aucune pagination initiale. Réévaluer avec des mesures et des sources autorisées ; aucun classement commun n’est prévu à ce stade.
- **Diffusion et mesure :** elles restent dans le chemin V1.0, mais conditionnées aux décisions de capacité, consentement, prestataire et cadre légal. Ce cadrage n’autorise aucun envoi ni suivi réel.
- **Accueil/navigation :** conserver jusqu’à six réglementations les plus récentes ; ajouter une rubrique Actualités en V1.0 avec un type Wagtail `NewsPage` pour les articles manuellement saisis sous l’index `StandardPage` localisé. La source et l’image ont leurs champs de provenance ; aucune collecte externe ni donnée de démonstration n’est autorisée. Les liens légaux attendent des textes et destinations approuvés.

### 2.4 Mise à jour Q-21 — nom du projet (11 décembre 2026)

Le porteur retient **Africa-Chain** comme nom du projet et du nouveau dépôt GitHub. Les références applicatives, interfaces, métadonnées, images et documentation sont alignées sur ce nom. Cette décision ne confirme pas la disponibilité d’un nom de domaine, l’enregistrement juridique d’une marque ni le design final.
- Les arbitrages ci-dessus ne ferment pas les validations juridiques, techniques ou produit listées en §2.2.

## 3. État de départ constaté

### 3.1 Travail déjà présent et preuves disponibles

- Le dépôt contient le socle CMS/Wagtail, les pages typées de réglementation, ressources, glossaire et agenda, ainsi que l’interface Next.js localisée.
- L’annuaire dispose de modèles, administration, migration initiale, endpoints liste/détail/filtres et création authentifiée de revendication. Les routes frontend de liste et détail, recherche, filtres, pagination, erreurs et états vides sont présentes. Les accès depuis l’accueil et la navigation sont reliés.
- Les endpoints et paramètres de recherche de l’annuaire sont décrits dans OpenAPI ; les types TypeScript ont été générés. Les publications publiques et les revendications sont fermées par configuration par défaut.
- Dans le worktree vérifié précédemment : backend Ruff, formatage, mypy et vérification de migrations réussis ; 21 tests backend réussis. Frontend lint sans erreur (un avertissement `no-img-element` sur le logo), typecheck réussi, 44 tests réussis, build production réussi. OpenAPI `--validate --fail-on-warn` réussi. `git diff --check` réussi.
- Le 10 décembre 2026, après l’incrément de recherche unifiée et l’alignement du libellé de recherche de l’accueil : 46 tests frontend réussis, typecheck réussi et lint sans erreur (même avertissement préexistant `no-img-element`). Les routes de recherche FR/AR et l’accueil FR ont répondu HTTP 200 avec les textes attendus ; l’état vide traduit et le RTL arabe ont été vérifiés. Ces contrôles ne remplacent pas les tests E2E, la revue visuelle complète ou la validation d’accessibilité ; aucun build de production n’a été relancé pour cet incrément.
- Le 10 décembre 2026, la commande `bootstrap_demo_page` a été testée : 11 tests CMS passent, Ruff check et format passent. La commande refuse maintenant de créer du contenu si `DEBUG` est désactivé ; le Dockerfile de production ne l’exécute pas.
- Le 10 décembre 2026, le contrat Wagtail consommé par Next.js a été documenté dans `Documentations/documentations-actualisées/03-contrats/api-wagtail-headless.md`. Le test API d’exclusion des pages avec `live=False` et la suite CMS passent (12 tests) ; Ruff check/format passent. La CI/OpenAPI n’a pas été modifiée : l’API Wagtail reste hors du schéma DRF.
- Le 10 décembre 2026, la fraîcheur des contenus reste explicitement dynamique : routes CMS/API en `force-dynamic`, appels Wagtail et annuaire avec `cache: "no-store"`, sans revalidation périodique. Un test du client CMS protège l’option `no-store`.
- Le 10 décembre 2026, après arbitrage du porteur, la navigation et la route Actualités localisées sont ajoutées. L’implémentation initiale réutilisait `StandardPage` ; elle est remplacée ci-dessous par un type d’article dédié à la demande du porteur. Les traductions fr/en/ar, le filtrage, la pagination et l’ordre de publication sont couverts par des tests frontend.
- Le 10 décembre 2026, à la demande du porteur, le modèle générique de pages d’actualité est remplacé par `NewsPage` : titre, résumé, corps, source, date d’origine facultative, image Wagtail, texte alternatif obligatoire si image et crédit. La migration `0005_newspage` ajoute le schéma sans créer d’enregistrement ; les médias sont stockés par le stockage Wagtail et référencés en base. Le CMS expose les champs et une rendition API ; les vues frontend liste/détail affichent l’image. Aucune actualité réelle n’est insérée faute de source, contenu et image autorisés fournis.
- Le 10 décembre 2026, l’accueil demande les réglementations triées par date avant la limite de six. Un test a révélé que PostgreSQL plaçait les dates nulles en tête ; le filtre de tri Wagtail les place maintenant en dernier. Les 14 tests CMS passent, dont les tests de tri/date nulle et de sélection `child_of`; Ruff, formatage et `manage.py check` passent.
- Le 10 décembre 2026, les 50 tests frontend passent, le typecheck passe et le lint ne signale aucune erreur (un avertissement `no-img-element` préexistant). L’essai visuel du nouveau parcours dans le navigateur partagé n’est pas validé : le runtime Next.js local produit une exception `Performance.measure` (« negative time stamp ») et le snapshot de développement ne montre pas le contenu final. L’API backend répond HTTP 200 et le stack n’a pas été redémarré.
- Le 10 décembre 2026, la suite API de l’annuaire comprend maintenant des tests de pagination stable (pages 1/2 et total), et de refus de revendication anonyme même lorsque la fonction est activée. Les 10 tests annuaire passent ; Ruff check/format passent. Les fiches de test restent isolées dans la base pytest.
- Contrôle navigateur ponctuel du 10 décembre 2026 : accueil, annuaire et recherche en fr/ar testés à 375, 768 et 1280 px ; les neuf cas par langue renvoient HTTP 200 et aucun débordement horizontal n’est détecté. Le menu mobile est visible, ouvrable au clavier et ses liens sont visibles ; la navigation desktop apparaît à 1280 px. Cela ne valide ni le rendu visuel complet ni l’accessibilité des autres parcours/composants.
- Contrôle clavier du 10 décembre 2026 : le lien « Aller au contenu » est le premier arrêt Tab et déplace le focus vers `#contenu` en fr/ar ; les formulaires de recherche de l’annuaire sont associés à leur label, soumettent la requête et affichent l’état sans résultat en fr/ar. Cela ne constitue pas un audit complet des lecteurs d’écran, contrastes, focus de tous les contrôles ou formulaires.
- Vérification documentaire du 10 décembre 2026 : 30 fichiers Markdown actifs contrôlés ; toutes les cibles de liens locaux trouvées existent. Les anciens chemins confirmés demeurent déplacés sous `Documentations/`.
- Ces preuves sont locales et concernent le worktree alors présent ; elles ne certifient pas un commit propre, une CI, une revue ou un déploiement.
- Le 17 décembre 2026, sur la branche locale `step2/access-hardening`, le lot de sécurisation des comptes et rôles a passé 40 tests CMS/annuaire et 5 tests comptes ; le test du composant « Mes demandes », le typecheck et le lint frontend passent. Ruff passe sur les fichiers backend concernés, mypy passe sur 6 modules, `makemigrations --check --dry-run` ne détecte aucun changement implicite et OpenAPI `--validate --fail-on-warn` passe. Le schéma DRF et les types TypeScript ont été régénérés. Ces résultats sont locaux, sans commit ni CI associée.
- Instantané historique du démarrage local (10 décembre 2026) : `directory.0001_initial` était appliquée et les endpoints observés renvoyaient zéro organisation, zéro pays et zéro taxonomie. Cet état a évolué : l’audit du 11 décembre constate le taxon `MA` actif et exposé par l’API taxonomie (voir [le rapport d’audit](audit-plan-continuite-2026-12-11.md)). Aucun enregistrement d’organisation ou de fiche d’annuaire n’a été créé.
- Contrôle navigateur ponctuel : `/fr` et `/fr/annuaire` répondent et affichent les états vides ; `/ar` expose `lang="ar"` et `dir="rtl"`. La vérification responsive ciblée des six routes fr/ar et du menu est consignée ci-dessus ; cela ne remplace pas les captures/revues sur l’ensemble des écrans, breakpoints, parcours clavier et traductions.

### 3.2 Référence Git et intégration

- Le dépôt source est `https://github.com/lma-sctech/Africa-Chain.git`. La branche de travail publiée est `main`, issue d’un commit racine initial qui ne reprend pas l’ancien historique local.
- `main` reste la référence publiée du dépôt ; le lot en cours est isolé sur la branche locale `step2/access-hardening`, créée à partir du travail local `lot3/accounts-directory`. Il n’est ni commité ni poussé à ce stade.
- Les vérifications décrites pour ce lot concernent le worktree local. Elles ne constituent pas une exécution CI attribuée à un SHA candidat ; la CI devra être observée après commit/PR cohérent.
- La CI lit le contenu du dépôt ; la publication GHCR est conditionnée par la réussite du job qualité et un push sur `main`. Vérifier les images publiées séparément.
- Toute évolution ultérieure passe par une branche/PR cohérente, une revue humaine et une CI attribuable au même SHA candidat.

### 3.3 Registre des dettes liées aux valeurs statiques

Pas de nouvelle donnée métier en dur. Les éléments connus suivants restent à traiter dans le lot indiqué ; les tests peuvent garder leurs propres fixtures.

| Dette connue | Emplacement / nature | Traitement prévu |
|---|---|---|
| La commande `bootstrap_demo_page` crée une page éditoriale de démonstration ; README indique qu’elle est appelée au démarrage Compose. | `backend/apps/cms/management/commands/bootstrap_demo_page.py`, configuration Compose et documentation. | Traité : commande refusée hors `DEBUG`; Compose ne l’appelle que dans son service de développement et le Dockerfile de production ne la lance pas. Test de non-exécution avec `DEBUG=false` ajouté. |
| Types de ressource et libellés `guide`, `template`, `report` dupliqués entre CMS et UI. | Modèle CMS, migrations historiques et composants frontend. | Décider et migrer vers une taxonomie dynamique dans un lot dédié ; ne pas modifier les migrations historiques. |
| Nom, slogan et marque dans configuration/réglages/catalogues de traduction. | Configuration site, settings et messages localisés. | Nom du projet centralisé et aligné sur Africa-Chain ; slogans, identité visuelle et domaine restent soumis aux arbitrages Q-21. |
| Langues et fuseau de service. | Settings et configuration i18n. | Langues activables par configuration compatible avec le framework ; aligner le fuseau sur une décision métier avant déploiement. |
| Slugs/ordre d’accès rapide des rubriques. | Configuration/navigation frontend. | Garder comme configuration de navigation si stable ; rendre éditorial si besoin de modification sans déploiement. Ne pas introduire de contenu d’exemple. |
| Libellés métier provisoires / valeurs d’environnement locales. | `.env.example`, Compose, textes i18n. | Distinguer strictement exemples locaux, configuration d’exploitation et données métier ; aucun secret ou URL locale en production. |

## 4. Périmètre et priorités

### Dans le chemin V1.0

- Socle d’édition et de publication, pages légales, comptes/profils/consentements lorsque les règles de données sont validées.
- Parcours publics réels : accueil, réglementation, ressources, glossaire, agenda, recherche et annuaire.
- Rubrique Actualités localisée, alimentée par des `NewsPage` publiées sous un index `StandardPage` CMS ; saisie éditoriale manuelle, sans import automatique ni contenu d’exemple.
- Annuaire V1.0 sans alimentation fictive : organisation, fiche, taxonomies, recherche/filtres, publication/modération et revendication selon les décisions validées.
- Veille et qualification seulement après la porte UI/API puis validation des sources et règles ; la donnée collectée n’est jamais publiée automatiquement.
- Diffusion et mesure seulement après décision de capacité, consentement, prestataire et cadre légal.
- Préparation technique et opérationnelle du lancement, suivie d’une décision humaine de Go distincte.

### Hors V1.0 ou explicitement reporté

- Collecte réelle avant les portes définies dans ce plan ; aucune exploration opportuniste de sources dans le cadre de l’UI.
- Transactions de fret, marketplace ouverte, comptes d’organisation avancés, paiements ou messagerie transactionnelle.
- Fonctions V1.1/V1.2 : analyses de marché, indicateurs chiffrés publics, annuaire des solutions SI, alertes personnalisées, appels d’offres, cartographie, newsletter reçue par boîte mail, IA et score de pertinence.
- Applications mobiles natives, microservices ou moteur de recherche dédié avant déclencheur mesuré.

## 5. Feuille de route exécutable

Chaque étape a un livrable et des critères de sortie. Des travaux peuvent être parallélisés uniquement lorsque leurs dépendances sont satisfaites et que la capacité est confirmée.

### Séquence de finalisation et dépendances

La finalisation suit les portes ci-dessous, sans date cible. Les étapes A à E achèvent et valident le socle UI/API ; **F ne démarre pas avant la sortie validée de E et les autorisations juridiques/source**. G et H restent conditionnelles aux décisions produit, données et exploitation. Un lot bloqué par une décision humaine reste explicitement en attente ; il ne reçoit ni valeur fictive ni approbation implicite.

| Ordre | Étape | Dépendances d’entrée | Livrable et critère de sortie | Décideurs / responsables attendus |
|---|---|---|---|---|
| 1 | A — Intégration du travail existant | Aucun ; préserver le worktree et établir l’attribution des changements. | Lots et propriétaires identifiés ; PR isolées ; contrôles et artefacts liés à chaque SHA candidat ; revue et fusion humaines consignées. | Porteur du dépôt et reviewers. |
| 2 | B — Décisions et acceptation de l’expérience | Inventaire A ; arbitrages produit disponibles. | Spécification d’écrans/états, mapping écran–API–permissions–acceptation et validation du périmètre UI. Les parcours restent génériques et le marché provisoire tant que les décisions correspondantes ne sont pas prises. | Porteur produit ; référents métier et linguistiques pour leurs sujets. |
| 3 | C — CMS, comptes et gouvernance | B pour les fonctions liées au produit ; décisions de données/personnelles avant tout traitement concerné. | Modèles éditoriaux et rôles testés ; administration/modération de l’annuaire ; comptes et consentements uniquement selon les règles approuvées ; migrations réversibles ; brouillons isolés de l’API publique. | Équipe technique, responsable des données et conseil juridique selon le sujet. |
| 4 | D — Parcours publics et contrats API | Critères B et contrats/socle C ; les travaux UI génériques peuvent avancer sans activer les fonctions bloquées. | Parcours CMS/annuaire/recherche intégrés, états vides/erreur explicites, navigation et liens réels, contrats documentés, aucun faux succès ni donnée métier fabriquée. | Équipe technique ; arbitrages produit au besoin. |
| 5 | E — Validation de l’UI/API avant collecte | Candidat D identifié par SHA ; environnements et fixtures maîtrisés. | Tests d’intégration et E2E, revues responsive/RTL/accessibilité, relecture linguistique et acceptation fonctionnelle/visuelle du porteur. **Porte obligatoire avant F.** | Porteur produit/UI et responsables QA/accessibilité/traduction. |
| 6 | F — Collecte et qualification autorisées | Sortie E acceptée ; Q-07, sources, réutilisation, conservation, purge et hébergement validés par les responsables compétents. | Registre et pipeline contrôlables, provenance et revue humaine, tests sur réponses contrôlées ; aucune publication automatique ou source non autorisée. Sans ces validations, l’étape reste bloquée et l’UI conserve ses états vides. | Porteur et responsables juridiques/données/source. |
| 7 | G — Diffusion et mesure | Décisions Q-02, T-05, T-06 et politique de données ; finalités, consentements et textes validés. | Newsletter, liste d’attente et mesure seulement si retenues et configurées ; tests de consentement, désinscription, sécurité et absence de fuite. Sinon ces fonctions restent désactivées/informatives, sans envoi ni tracking réel. | Porteur produit, responsable données/juridique et responsable exploitation. |
| 8 | H — Préparation au lancement | Lots requis terminés ; T-04, avis juridiques et politiques approuvés ; risques résiduels identifiés. | Préproduction et exploitation vérifiées, procédure de migration/retour arrière, dossier Go/No-Go complet. La mise en production exige ensuite un Go humain explicite. | Porteur, responsables exploitation/sécurité et responsables juridiques. |

**Chemin critique :** A → B → C/D → E → (approbations Q-07 et sources) → F ; G dépend de ses décisions propres et peut rester désactivée ; H dépend des lots retenus et de T-04. Les validations externes ne sont pas remplacées par une tâche de développement.

### Étape A — Sécuriser et découper le travail existant

- [x] Inventorier les changements locaux par lot et par risque ; distinguer déplacements documentaires confirmés, socle CMS/annuaire, UI/API publique, migration Next.js/Sentry, Compose et CI. L’attribution individuelle reste à confirmer avant staging.
- [x] Préserver les déplacements documentaires confirmés sous `Documentations/` et vérifier les liens locaux des documents actifs : 30 fichiers contrôlés, aucune cible manquante.
- [x] Créer une référence initiale propre pour Africa-Chain sur `main`, sans reprendre l’historique antérieur ni forcer l’écriture sur le dépôt distant.
- [ ] Découper le worktree en PR cohérentes selon l’ADR 0015 ; ne pas mélanger modifications sans lien ni inclure de fichiers dont le propriétaire est incertain.
- [ ] Rejouer sur chaque commit candidat les contrôles réellement affectés : lint, format, types, tests, migrations, schéma OpenAPI, audit de dépendances, build et tests d’images pertinents.
- [x] Examiner le workflow CI et la configuration Sentry du worktree : permissions minimales observées, publication d’images réservée au push sur `main`, artefact OpenAPI, et collecte automatique des informations utilisateur, cookies, en-têtes, corps HTTP et paramètres d’URL désactivée. Vérifier les réglages effectifs sur un SHA candidat et en déploiement reste requis.
- [ ] Obtenir une CI verte et un artefact OpenAPI attribuables au SHA initial Africa-Chain ; traiter tout écart avant de considérer l’intégration validée.
- [ ] Après fusion humaine, vérifier les images et tags réellement publiés ; ne pas assimiler build local, job ignoré ou PR verte à une publication GHCR.

**Sortie :** périmètre attribuable et relu, PR isolées, preuves reproductibles sur les SHAs concernés. Aucun changement utilisateur n’est supprimé.

### Étape B — Fermer les décisions qui conditionnent le produit et valider l’expérience

- [x] Reporter les cadrages confirmés de §2.1 au registre de décisions : l’ADR 0005 porte l’addendum Q-18 (fr/en/ar visés au lancement). Le Maroc reste provisoire.
- [x] Consigner le report de Q-03/Q-04 : parcours génériques, sans personnalisation, tant que P8/P7 et les 2–3 personas prioritaires ne sont pas définis.
- [ ] Réconcilier Q-01 avec le taxon `MA` actif constaté dans la migration et l’API ; consigner l’arbitrage puis aligner le comportement et la documentation.
- [ ] Résoudre Q-03/Q-04 uniquement avant toute personnalisation, segmentation ou promesse de parcours par persona.
- [ ] Confirmer le marché Q-01 avant toute activation de marché, filtre pays, collecte ou publication ciblée.
- [ ] Consigner le niveau de traduction attendu pour fr/en/ar, le repli en absence de traduction et le processus de relecture.
- [ ] Établir une spécification courte des pages et états : but, ordre des blocs, actions, source API/CMS, vide, chargement, erreur, indisponibilité, bureau/tablette/mobile.
- [x] Effectuer une comparaison technique initiale avec `Documentations/documentations-actualisées/07-prototypes/maquette-v2/` et E-01 à E-21 ; les statuts observés et dépendances sont dans la matrice ci-dessous. La validation visuelle et produit reste ouverte.
- [x] Établir la cartographie technique initiale écran ↔ module/API/CMS ↔ permission ↔ critères vérifiables ; le détail d’acceptation visuelle et produit reste subordonné à la spécification et à sa validation.
- [ ] Faire valider les parcours fonctionnels et visuels retenus avant d’étendre l’UI.
- [ ] Ouvrir/mettre à jour les ADR lorsque le porteur tranche un point d’architecture ou de produit ; un ADR « Proposé » n’est pas une décision.

#### Cartographie technique vérifiée des parcours existants

Cette cartographie couvre les parcours présents dans le worktree ; elle ne vaut pas validation visuelle du produit et ne déduit aucun rôle non défini.

| Écran / route | Module et API | Permission / publication | Critère d’acceptation vérifiable | État / manque |
|---|---|---|---|---|
| `/{locale}` — accueil | Next.js `loadHomeContent` → API Wagtail `/api/v2/pages/` pour les rubriques éditoriales. | Lecture publique des pages publiées dans la locale ; `force-dynamic` et `no-store`. | Sections affichent contenus publiés, état vide honnête ou erreur visible ; recherche mène à la recherche unifiée. | Présent ; spécification et revue complète à valider. |
| `/{locale}/{rubrique}` — listes CMS | Next.js `loadContentCollection` → Wagtail `PagesAPIViewSet`, type et champs par rubrique. | Lecture publique des pages publiées et de la locale demandée. | Recherche, pagination, détails, état vide et erreur ; pas de brouillon ni contenu fictif. | Présent ; tests d’intégration de pagination/filtres à compléter. |
| `/{locale}/actualites` (slug localisé) | `loadContentCollection("news")` résout l’index `StandardPage`, puis liste ses `NewsPage` enfants via Wagtail `child_of`. | Articles publiés de la même locale ; enfants directs uniquement ; aucune collecte externe. | Recherche/pagination ; tri par date de publication ; absence d’index = état vide ; image via rendition Wagtail ; API indisponible = erreur visible. | Présent ; contrat frontend et tests API ciblés ajoutés ; validation visuelle à faire en E. |
| `/{locale}/{slug}` — détail CMS | Next.js `getContentPageBySlug` → Wagtail Pages API. | Lecture publique des pages publiées ; champs spécifiques autorisés par modèle. | Détail correct par locale et type ; erreurs visibles ; sources et liens sûrs. | Présent ; revue E2E et langues à compléter. |
| `/{locale}/recherche?q=…` | `searchSite` → Wagtail et `/api/v1/directory/organizations/`. | Pages CMS publiées ; annuaire public soumis à `DIRECTORY_PUBLIC_LISTINGS_ENABLED`, puis fiches publiées, vérifiées et pays actifs. | Groupes distincts, maximum 20 par source, aucun résultat partiel présenté comme complet si une source échoue. | Présent ; qualité fr/en/ar à éprouver avec des données autorisées. |
| `/{locale}/annuaire` et `/{locale}/annuaire/{slug}` | Client Directory → endpoints liste, filtres et détail DRF. | `AllowAny`, mais données fermées par défaut ; si activées, fiches publiées/vérifiées et pays actif uniquement. | Filtres depuis l’API ; détails uniquement publics ; pagination, états vide/erreur corrects. | Présent ; back-office annuaire réservé au rôle de revue ; E2E et gestion des doublons restent à valider. |
| `/api/v1/directory/claims/` | `DirectoryClaimView` : POST pour créer, GET pour consulter l’historique du membre connecté. | POST exige un membre actif avec profil et e-mail actuel vérifié ; GET est filtré par utilisateur. L’annuaire public et les revendications restent désactivés par défaut. | Aucun accès aux revendications d’un autre compte ni aux notes internes ; 503 si une fonction requise est fermée. Le frontend « Mes demandes » montre statut et dates. | Tests API d’isolement, vérification e-mail et historique ; UI profil localisée ajoutée. |
| `/api/preview` → `/fr/apercu` | Route Next.js puis `/api/v2/page_preview/` avec `content_type` et `token`. | Jeton d’aperçu requis ; route `noindex`; distincte de l’API publique des pages. | Brouillon visible uniquement dans l’aperçu valide ; version publique inchangée ; jeton absent/invalide rejeté. | Présent et couvert par tests ciblés ; parcours E2E CMS à compléter. |
| `/cms/` — administration | Administration Wagtail et modèles éditoriaux. | Rédacteur peut créer/modifier et soumettre ; éditeur-publicateur approuve via workflow ; auto-approbation bloquée même pour superuser. | Groupes rédacteur/éditeur-publicateur non cumulables ; le groupe de revue annuaire n’a pas accès au CMS. MFA selon hébergement reste à décider. | Rôles provisionnés par commande idempotente et tests d’accès/workflow. |
| Comptes, pages légales, newsletter, liste d’attente, analytics | Aucun parcours public opérationnel complet identifié dans le périmètre actuel. | Dépend des décisions de données, consentement, cadence, prestataire et cadre légal. | Aucun faux succès ; activation seulement après validation et configuration. | Bloqué/conditionnel selon §2.2 et étapes C/G. |

Cette première cartographie satisfait le repérage technique écran/API/permission ; le mapping détaillé de chaque critère d’acceptation après validation de la spécification reste à compléter.

#### État technique initial des corrections E-01 à E-21

La maquette et le plan de développement sont comparés à l’UI présente, sans recopier leurs données fictives. « Conforme » signifie que l’écart visé est absent ou corrigé dans le périmètre actuel ; cela ne vaut pas validation visuelle du porteur.

| Écart | État observé dans le projet | Suite / dépendance |
|---|---|---|
| E-01 — Marketplace / liste d’attente fret | Pas de page `/fret` ni de formulaire de liste d’attente. | Fonction conditionnelle HUB-16 en G ; décider les champs/finalités avant tout formulaire. |
| E-02 — pays et chiffres de marché | Aucune fiche d’organisation n’est préremplie. La taxonomie expose actuellement le pays `MA` ; aucun compteur « + N pays » n’est affiché. | Les filtres et labels proviennent de l’API/DB. Résoudre l’écart Q-01 avant toute activation de marché ou contenu géociblé. |
| E-03 — chiffre de croissance | Aucun chiffre de marché affiché. L’accueil montre jusqu’à six fiches CMS récentes ; source/date s’affichent lorsqu’elles existent. | Décision du porteur : conserver les six plus récentes. L’API trie par `issue_date`, place les dates nulles en dernier avant la limite et ce comportement est couvert par un test de régression. |
| E-04 — Intelligence Marché | Tuile absente. | Conforme au retrait V1.0 ; garder hors périmètre jusqu’à décision V1.1. |
| E-05 — Solutions & Technologies | Tuile absente. | Conforme au retrait V1.0. |
| E-06 — notifications et cloche | Pas de cloche ni de notifications dans l’en-tête. | Conforme aux fonctions reportées ; ne pas réintroduire avant décision de version. |
| E-07 — communauté et compte | Pas de tuile communauté ni de parcours de création de compte en UI. | Le compte/profil est à spécifier en C après gouvernance des données et décisions produit ; pas de promesse de valeur fictive. |
| E-08 — formations | Aucun contenu de formation codé en dur. Les ressources et événements sont alimentés par CMS ; aucun filtre « formation » spécifique observé. | Rester piloté par le CMS ; n’ajouter un filtre qu’après validation de taxonomie/contenu. |
| E-09 — glossaire / Incoterms | Rubrique Glossaire dynamique présente ; aucune donnée Incoterms préchargée. | Ne pas promettre la présence d’Incoterms tant qu’un éditeur n’a pas validé et publié ces contenus. |
| E-10 — éléments « à la une » collectés | Aucun carrousel ni élément collecté mis en avant. | Dépend de F (collecte autorisée) et d’une sélection éditoriale ; aucune reprise avant Q-07. |
| E-11 — carrousel automatique | Aucun carrousel à lecture automatique. | Conforme à l’évitement du risque d’autoplay ; réévaluer seulement si un carrousel est explicitement retenu. |
| E-12 — newsletter | Pas de formulaire newsletter ni d’envoi réel. | Conditionnel à Q-02, T-06, consentements et textes validés en G. |
| E-13 — pied de page légal | Le pied de page contient la marque et la navigation, sans mentions légales, politique, contact ou « à propos ». | Décision du porteur : attendre les textes et destinations approuvés avant d’ajouter les liens ; pas de placeholders publics. |
| E-14 — langues, RTL et CSS logique | Sélecteur fr/en/ar présent ; le lint vérifie les propriétés CSS logiques ; aucun `<br>` ni propriété physique recherchée trouvé dans les sources frontend interrogées. | Conformité technique de base ; revue complète RTL, contenu et traduction reste à faire en E. |
| E-15 — entrée par persona | Accueil générique sans sélection de persona. | Conforme à la décision de différer Q-03/Q-04 ; ne pas personnaliser avant arbitrage. |
| E-16 — police tierce | Inter est fournie localement par `@fontsource-variable/inter`, importée dans `globals.css`. | Conforme à l’hébergement local de police ; confirmer le comportement dans l’image de production. |
| E-17 — navigation | La rubrique Actualités est ajoutée aux routes localisées et à la navigation ; les articles sont des `NewsPage` enfants directs d’un index `StandardPage` CMS localisé. | Décision du porteur : modèle manuel avec image et provenance ; schéma/API/UI ajoutés sans entrée fictive. Sans index ou article publié, état vide. Fret reste conditionnel et À propos attend son contenu approuvé. |
| E-18 — état visiteur/connecté | Aucun compte ni état connecté/non connecté visible. | Manquant/conditionnel à l’implémentation des comptes en C ; ne pas simuler une connexion. |
| E-19 — recherche | Recherche fonctionnelle CMS + annuaire ; libellé/placeholder correspondent à ces deux sources, résultat vide/erreur explicite. | Conforme au périmètre actuel ; qualité fr/en/ar à éprouver sur données autorisées. |
| E-20 — marque | `siteConfig` centralise le nom et le logo ; slogans/description sont en i18n ; Africa-Chain est le nom du projet retenu. | Le domaine et l’identité visuelle finale restent à valider ; le prototype n’est pas une approbation de marque. |
| E-21 — contenu de démarrage fictif | `bootstrap_demo_page` est bloquée si `DEBUG=false` ; aucune donnée métier d’annuaire n’est semée. | Garde dev/test en place ; le contenu éditorial réel dépend d’un éditeur et ne doit pas être simulé en production. |

**Sortie :** décisions impactant l’interface traçables ; parcours et critères acceptés ; éléments non décidés explicitement bloqués ou configurables.

### Étape C — Terminer le socle éditorial, comptes et gouvernance des données (L1)

- [ ] Vérifier les modèles de pages Wagtail : actualités, réglementation, ressources, glossaire, événements et pages fixes ; documenter les champs publics, locales et relations requises.
- [ ] Compléter les rôles visiteur, membre, éditeur et administrateur, ainsi que les permissions de rédaction, relecture, publication, dépublication et gestion des revendications. Le sous-périmètre validé ci-dessous est livré ; la gouvernance des comptes au sens large reste à terminer.
- [x] Sécuriser les revendications de l’annuaire : compte membre actif avec profil et e-mail d’inscription vérifié côté serveur ; historique « Mes demandes » filtré par utilisateur connecté, sans notes internes ; comptes isolés même si plusieurs membres revendiquent la même organisation. Une adresse exacte reste unique par compte ; les collègues peuvent utiliser des adresses différentes du même domaine. Les propositions de modification après approbation sont reportées.
- [x] Séparer les rôles opérationnels : rédacteur Wagtail soumet, éditeur-publicateur valide via workflow et ne peut pas approuver son propre contenu ; les deux groupes ne peuvent pas se cumuler. Le groupe « Revue annuaire » gère organisations, fiches et revendications dans Django Admin, sans suppression ni publication CMS. Provisionnement idempotent via `python manage.py configure_access_roles` ; test de permissions et de workflow ajouté.
- [ ] Définir avec le responsable de données/juridique la politique de confidentialité, finalités, base légale, versions de consentement, conservation, retrait, export et suppression ; ne pas inventer de texte légal.
- [ ] Implémenter les comptes et profils V1.0 après validation : inscription/connexion, profil progressif, langue, persona uniquement après Q-03, préférences nécessaires, consentements versionnés, export et suppression.
- [ ] Définir les exigences d’accès renforcé/MFA selon le choix d’hébergement et le risque ; les rôles et permissions du périmètre CMS/annuaire sont configurés et couverts par tests, mais MFA reste à décider.
- [ ] Finaliser le parcours d’administration de l’annuaire : validation, publication/retrait, vérification, revue des revendications, traçabilité et gestion des doublons.
- [ ] Vérifier la réversibilité des migrations de schéma, les contraintes d’intégrité et leur compatibilité avec les données déjà présentes ; effectuer les migrations seulement sur les environnements autorisés.
- [x] Restreindre l’initialisation automatique du contenu de démonstration au développement/test : commande bloquée quand `DEBUG=false`, Compose local en mode développement et aucune exécution dans l’image de production. Test de non-exécution et tests CMS ciblés réussis.
- [ ] Définir la taxonomie dynamique nécessaire à l’UI sans données métier fabriquées ; ne charger des valeurs initiales qu’après décision et source autorisée.
- [ ] Évaluer la dette `StandardPage` et garantir la compatibilité des consommateurs ou documenter une migration explicite ; l’actualité utilise maintenant un type dédié.
- [ ] Tester aperçu, brouillon, publication/dépublication et séparation des droits : l’API publique ne doit jamais exposer un brouillon ; l’aperçu exige un jeton valide et n’affecte pas la version publique.

**Sortie :** édition et administration utilisables avec permissions testées ; données personnelles gouvernées ; aucun contenu de démonstration en production ; aucun brouillon public.

### Étape D — Achever l’UI publique et les contrats CMS/API avant toute collecte

- [ ] Finaliser l’accueil selon la spécification validée : contenu CMS réel ou états vides honnêtes, navigation utile, recherche réellement branchée et accès V1.0.
- [x] Aligner le libellé et le placeholder de recherche de l’accueil en fr/en/ar sur les sources réellement couvertes (CMS et annuaire), sans promettre des catégories non encore disponibles.
- [ ] Compléter listes, détails, filtres et pagination des rubriques retenues (Actualités, réglementation, ressources, glossaire, agenda), sans liens décoratifs ni destinations fictives.
- [x] Compléter l’annuaire : routes de liste/détail, labels fr/en/ar, filtres issus de l’API, états vide/erreur, pagination et navigation ; tests frontend/backend réussis. L’API reste fermée par défaut et la base sans fiches métier.
- [x] Brancher la recherche sur les API CMS et annuaire existantes, en parallèle et par groupes de résultats ; chacune conserve ses règles de publication. Les listes sont limitées à 20 résultats par source ; l’état vide et l’indisponibilité sont affichés, sans présenter des résultats partiels comme complets. Tests unitaires ciblés réussis.
- [x] Valider le comportement initial de recherche : groupes séparés, ordre natif de chaque source, maximum de 20 résultats par source et sans pagination ; réévaluation après mesures. Aucun classement commun n’est introduit.
- [x] Ajouter la rubrique Actualités localisée avec un type `NewsPage` manuel sous un index CMS `StandardPage` localisé ; seuls les enfants directs publiés sont listés et l’index absent produit un état vide. Aucun seed ou collecte externe ; tests frontend et API ciblés réussis.
- [x] Garantir le top 6 des réglementations par date avant limite, avec dates nulles en dernier ; test API de régression réussi.
- [ ] Vérifier la qualité de recherche en fr/en/ar avec des données et sources autorisées ; ne pas inventer de jeux de données métier pour cette validation.
- [ ] Décider si l’accueil nécessite un endpoint d’agrégation ou si les appels frontend actuels sont suffisants ; documenter le choix par mesures et tests, pas par spéculation.
- [x] Documenter les contrats Wagtail consommés par le frontend (types, champs, locales, erreurs, pagination, publication, tri et aperçu) et leur validation hors OpenAPI DRF dans `Documentations/documentations-actualisées/03-contrats/api-wagtail-headless.md` ; 14 tests CMS passent, dont les tests de tri/date nulle, d’enfants directs et d’exclusion des brouillons.
- [x] Définir la fraîcheur actuelle : routes dynamiques et clients API en `no-store`, sans cache/revalidation tant qu’aucune stratégie n’est validée ; le test du client CMS protège `no-store`. Les parcours de publication/dépublication doivent être ajoutés si une revalidation est introduite.
- [ ] Harmoniser les composants et jetons visuels avec les décisions retenues, sans recopier les images ou données fictives de la maquette.
- [ ] Achever en-tête, navigation responsive, sélecteur de langue, états connecté/non connecté et pied de page avec des destinations réelles.
- [ ] Ajouter les pages légales dans le CMS quand leurs textes et propriétaires sont validés ; ne pas simuler de consentement ni de conformité.
- [ ] Vérifier chaque action interactive, formulaire et lien ; aucun faux succès d’inscription, d’envoi ou de revendication.

**Sortie :** parcours publics V1.0 navigables avec API/CMS réel ou états vides explicites ; aucun besoin de données collectées pour comprendre ou tester l’interface.

### Étape E — Vérifier l’UI et prononcer la porte avant collecte

- [ ] Ajouter et exécuter des tests d’intégration/API pour les réponses publiées, locales, pagination, filtres, erreurs, permissions, brouillons et aperçu.
- [x] Renforcer les tests API annuaire avec pagination stable/total et permission de revendication authentifiée (requête anonyme refusée), en utilisant des fixtures de test ; 10 tests annuaire passent. Les validations CMS locale, brouillon et aperçu sont suivies séparément ci-dessus ; une intégration exhaustive reste à faire.
- [ ] Ajouter des parcours E2E pour accueil, recherche, langues, détail, annuaire vide, annuaire alimenté par fixture de test, connexion et aperçu.
- [ ] Vérifier visuellement les écrans aux largeurs mobile étroite, tablette et bureau ; corriger débordements et hiérarchie visuelle.
- [x] Effectuer un contrôle de débordement et d’accès au menu sur accueil, annuaire et recherche en fr/ar à 375, 768 et 1280 px : aucun débordement détecté ; menu mobile ouvrable au clavier. Contrôle de fumée seulement, distinct de la revue visuelle et accessibilité complètes.
- [x] Vérifier le lien d’évitement et la soumission clavier de la recherche d’annuaire en fr/ar ; focus `#contenu`, labels reliés et état sans résultat confirmé. Cela ne remplace pas l’audit d’accessibilité complet.
- [ ] Vérifier RTL arabe dans navigation, recherche, filtres, pagination, formulaires, icônes directionnelles et alertes.
- [ ] Parcourir au clavier et avec technologies d’assistance les parcours principaux ; vérifier focus, lien d’évitement, labels, annonces d’état, contrastes et mouvement réduit.
- [ ] Faire relire les textes UI français, anglais et arabe par des personnes compétentes ; consigner les écarts et corrections.
- [x] Traiter l’avertissement `no-img-element` du logo par une décision documentée, sans refonte ni dépendance injustifiée : logo encore absent (`siteConfig.logo === null`), placeholder conservé et règle ESLint désactivée uniquement sur cette balise avec justification ; `npm run lint` passe.
- [ ] Faire relire le résultat fonctionnel et visuel par le porteur ; consigner son acceptation ou les réserves.
- [ ] N’ouvrir l’étape de collecte qu’après validation de sortie UI/API et décision explicite du porteur. Cette porte de projet ne remplace ni l’avis juridique ni l’autorisation des sources.

**Sortie :** UI et socle backend acceptés avant l’ajout de collecte réelle ; preuves locales et CI liées au même candidat ; réserves visibles.

### Étape F — Ajouter la veille et la qualification, uniquement après la porte juridique (L2 différé)

**Condition d’entrée :** sortie de l’étape E ; inventaire qualifié ; Q-07 décidé avec avis juridique ; règles de collecte, de stockage, de réutilisation, de purge et d’hébergement documentées. En l’absence d’une condition, le lot reste bloqué et l’UI conserve ses états vides.

- [ ] Constituer l’inventaire des sources par propriétaire, pays, langue, type, statut d’autorisation, provenance et règle de réutilisation ; ne pas collecter pour « tester » une source non autorisée.
- [ ] Décider si un pilote technique est autorisé et sur quelles sources ; limiter le pilote à un objectif, une durée et des mesures convenus, garder ses résultats privés et supprimer ce qui doit l’être.
- [ ] Implémenter le registre des sources et paramètres éditables, dont fréquence, méthode, limite de requêtes, statut juridique, règle de reprise et statut actif/en pause.
- [ ] Construire les collecteurs par type autorisé (flux, HTML ciblé, PDF, saisie manuelle) avec agent identifié, respect des limites des sources, cache HTTP, reprise prudente et arrêt sur erreurs répétées.
- [ ] Construire ingestion et provenance : trace de collecte, URL canonique, versions, dates, langue, empreintes et éventuel stockage objet selon politique de conservation validée.
- [ ] Appliquer les limites de réutilisation au moment de normaliser et de servir ; par défaut conservateur tant que la règle applicable n’est pas décidée. Ne jamais exposer de texte intégral non autorisé.
- [ ] Ajouter déduplication explicable, regroupement en sujets, classification par taxonomies dynamiques et versionnement des règles.
- [ ] Calculer les scores internes uniquement selon règles versionnées et motifs explicables ; aucun score public sans décision formelle.
- [ ] Créer la file de revue éditoriale et l’écran de santé des collectes ; toute publication requiert les validations définies, avec revue obligatoire des contenus réglementaires.
- [ ] Enregistrer les réponses de collecte comme fixtures anonymisées/contrôlées pour les tests ; les tests ne doivent pas dépendre de sites tiers en direct.
- [ ] Tester blocage des sources non autorisées, erreurs, reprises, changements de structure, doublons, conservation/purge, provenance et limites d’extraits.
- [ ] Brancher le fil et les fiches réglementaires à l’UI uniquement pour du contenu publié et autorisé ; conserver une relecture éditoriale humaine avant publication.

**Sortie :** pipeline contrôlable et testable, sources traçables, règles de réutilisation appliquées, aucune publication automatique ou non autorisée.

### Étape G — Recherche, diffusion et mesure (L3/L4)

- [ ] Après autorisation, étendre la recherche aux contenus collectés publiés ; l’UI agrège déjà les pages CMS et l’annuaire sans nouvel index ni moteur dédié. Respecter les autorisations et règles de publication.
- [ ] Vérifier la qualité de recherche pour fr/en/ar et définir les limites connues ; ne pas introduire de moteur externe avant un besoin mesuré.
- [ ] Implémenter newsletters seulement après décision Q-02, validation des textes/consentements, sélection de T-06 et configuration d’envoi contrôlée.
- [ ] Implémenter abonnements, segments autorisés, consentement versionné, confirmation, désinscription et journal d’audit ; Mailpit demeure le seul destinataire de test local.
- [ ] Ajouter la liste d’attente HUB-16 après décision produit sur les champs nécessaires et leur finalité ; aucun engagement de transport ou transaction n’est suggéré.
- [ ] Construire les indicateurs métier à partir d’événements définis et validés ; Q-08 reste sans seuil par défaut et le tableau ne présente pas d’objectifs inventés.
- [ ] N’activer une mesure d’audience qu’après décision T-05, analyse des données et configuration explicitement fournie ; sans configuration, le script ne se charge pas.
- [ ] Tester consentement, export/suppression, fréquence réelle, erreurs de prestataire, désinscription, sécurité anti-abus et absence de fuite de données.

**Sortie :** diffusion et mesure réelles seulement si leurs décisions et prérequis sont satisfaits ; sinon fonctions fermées ou informatives, sans simulation de succès.

### Étape H — Préparation au lancement et exploitation (L5)

**Condition d’entrée :** lots requis terminés, politiques approuvées, choix d’hébergement T-04 et avis juridiques applicables obtenus. Cette étape prépare la décision de Go ; elle ne la prend pas.

- [ ] Choisir hébergement, région, sous-traitants, stockage, sauvegardes et mesures de transfert après avis juridique ; ne pas exposer de données personnelles dans un environnement non validé.
- [ ] Configurer domaines, TLS, proxy de confiance, hôtes, en-têtes, HSTS, CSP, cookies, CSRF, limites de débit et gestion des secrets selon le déploiement réel.
- [ ] Vérifier permissions, MFA des administrateurs, audit des actions, règles de rétention, purge, sauvegarde et restauration sur l’environnement retenu.
- [ ] Construire et vérifier les images de production ; aucun compte, contenu démo, secret, configuration locale ou outil Mailpit ne doit être disponible publiquement.
- [ ] Exécuter contrôles de sécurité, dépendances, tests de charge adaptés, observabilité et procédures d’incident ; corriger ou faire accepter formellement les risques.
- [ ] Compléter audit d’accessibilité et parcours E2E en fr/en/ar, notamment RTL, formulaires, compte et contenus publiés.
- [ ] Établir la procédure de migration et de retour arrière ; appliquer les migrations de schéma en préproduction après sauvegarde, sans semer de fausses données.
- [ ] Vérifier contenu de démarrage, liens légaux et traductions ; seuls les contenus autorisés et validés sont publiés.
- [ ] Constituer un dossier de Go/No-Go comprenant preuves, risques résiduels, propriétaires, statut juridique et procédure de retour arrière.
- [ ] Obtenir la décision humaine de lancement. Sans Go explicite, rester en environnement privé.

**Sortie :** préproduction vérifiée et dossier de décision complet ; pas de mise en production implicite.

## 6. Définition du terminé pour chaque lot

- Changement borné, relié à un critère d’acceptation, relu et livré dans une PR dédiée.
- Tests adaptés au risque : pytest pour règles métier/API, Vitest pour logique/composants, E2E pour parcours, tests de collecteurs sur réponses contrôlées.
- Ruff/format/mypy, ESLint, TypeScript, tests, migrations et génération OpenAPI exécutés selon le périmètre ; aucune erreur ignorée silencieusement.
- Aucune dérive entre contrat API, schéma OpenAPI, types générés et consommateurs ; l’API Wagtail possède une méthode de validation documentée.
- États vide, erreur et indisponibilité honnêtes ; les erreurs ne sont pas converties en résultats vides présentés comme succès.
- Textes dans les catalogues i18n ; aucune valeur métier fictive dans l’UI ou le code ; layouts utilisant les propriétés CSS logiques.
- Permissions, publication et protection des données vérifiées ; aucun brouillon ou champ interne dans une réponse publique.
- Vérifications d’accessibilité et RTL correspondant aux composants livrés.
- Résultats attribuables au SHA candidat, CI verte avant fusion, décision de fusion humaine consignée.
- Documentation directement concernée et ce plan mis à jour avec preuves et état réel.

## 7. Principaux risques et réponses

| Risque | Réponse prévue |
|---|---|
| Confondre l’autorisation de développer (ADR 0015) avec une autorisation de collecter ou publier. | Portes séparées : validation UI/API, décision du porteur, autorisation des sources et avis juridique. |
| Transformer les choix provisoires de marché, marque, langue ou personas en règles immuables. | Configuration et données administrables ; statut provisoire visible ; aucun persona ou marché fictif activé. |
| Construire une UI dépendant de données inexistantes. | États vides/erreur, API testée et fixtures uniquement dans les tests ; aucun faux chiffre ou contenu. |
| P8 est choisi seul mais non défini et Q-03 requiert 2–3 personas. | Garder la personnalisation bloquée ; obtenir la définition de P8, les autres priorités et le statut de P7. |
| Appeler une page de démonstration automatiquement en production. | Isoler la commande de bootstrap et vérifier le comportement d’image/environnement avant déploiement. |
| Données sensibles ou jetons transmis à Sentry, logs ou outils tiers. | Minimisation, filtrage, revue des captures, tests de configuration et secrets hors dépôt. |
| La collecte directe dépend de sites tiers instables ou juridiquement non autorisés. | Repousser le lot, source par source, respecter limites et droits, tester sur fixtures contrôlées, pause sur erreurs. |
| Perdre des changements locaux existants lors du découpage de PR. | Inventaire fichier par fichier, propriétaire explicite, aucune commande destructive, revue avant staging. |
| Présenter une validation locale ancienne comme CI du candidat. | SHA, sorties de commande et runs CI enregistrés ensemble dans le rapport de validation. |

## 8. Suivi des fonctions après la V1.0

À garder hors de ce chemin d’exécution, sauf nouvelle décision formelle et plan séparé :

- V1.1 : analyses éditoriales, indicateurs de marché, solutions SI, calculateurs, alertes personnalisées, score de pertinence, boîte de newsletters reçues, assistance IA interne si autorisée.
- V1.2 : appels d’offres et cartographie.
- Phase 2 : transactions/bourse de fret, organisations avancées, isolation multi-organisation, pièces jointes et rôles organisationnels.
- Backlog conditionnel : moteur de recherche dédié ou vectoriel seulement si les limites de la recherche actuelle sont mesurées ; WhatsApp seulement après stabilisation et validation de la newsletter.

## 9. Références de suivi

- [Index des ADR](../04-decisions/adr/README.md) et [ADR 0015 — dérogation au gel](../04-decisions/adr/0015-derogation-gel-lots.md).
- [Architecture actuellement observée](../02-architecture/architecture-et-donnees.md).
- [Contrat API Wagtail](../03-contrats/api-wagtail-headless.md).
- [Ligne directrice produit](../01-produit/ligne-directrice.md).
- [Maquette v2](../07-prototypes/maquette-v2/) : prototype, pas référence visuelle validée.
- Les plans et preuves remplacés du sprint 0 ont été supprimés comme documents obsolètes ; voir l’[audit de réorganisation documentaire](audit-reorganisation-documentaire-2026-12-11.md) pour la portée du nettoyage.
