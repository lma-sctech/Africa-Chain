# Africa-Chain — Plan directeur de la suite du développement

**Statut :** plan actif unique pour achever le périmètre V1.0
**Mode de suivi :** étapes ordonnées par dépendances, sans dates ni échéances
**Références :** la ligne directrice produit et les décisions ADR acceptées définissent le cadrage ; l’architecture décrit le code observé ; ce plan suit l’exécution et son état vérifiable. Les ADR proposés et les documents archivés ne valent pas décisions courantes.
**Dernier audit de complétude :** [résultat du 11 décembre 2026](audit-plan-continuite-2026-12-11.md).

> **Mise à jour de périmètre — 16 décembre 2026 :** lire ce plan avec la [vision produit V2](../01-produit/vision-et-feuille-de-route-v2.md) et la [politique d’accès](../01-produit/politique-acces-public-et-comptes.md), qui prévalent en cas de divergence. Le dépôt Africa-Chain ne réalise pas la collecte ni le traitement automatisés : ces travaux appartiennent à un projet distinct. La V1 avance par contenus éditoriaux saisis et validés et par imports manuels sous gouvernance.

Ce plan remplace le suivi limité à l’UI et au socle backend. Il couvre la consolidation du travail déjà présent dans le dépôt, la réalisation des parcours V1.0, les fonctions différées, puis la préparation au lancement. Les plans redondants remplacés ont été supprimés après audit ; les décisions utiles et les preuves datées sont conservées dans ce corpus.

## 1. Cap et règles non négociables

### Objectif

Livrer progressivement le noyau V1.0 d’Africa-Chain : un hub d’information logistique éditorial, sourcé, multilingue et utile aux professionnels, avec un annuaire préparé et alimenté seulement lorsque cela est autorisé. Le périmètre fonctionnel de référence comprend HUB-01, HUB-03, HUB-05, HUB-07, HUB-08, HUB-12, HUB-13, HUB-14, HUB-16 et HUB-17.

La priorité confirmée est de **terminer le socle UI/API, lancer les premières rubriques éditoriales, ajouter les ressources téléchargeables, puis importer manuellement le glossaire et l’annuaire fournis par le porteur**. La collecte et le traitement automatisés relèvent d’un projet distinct ; une intégration ultérieure nécessite un contrat convenu entre les projets. Ce plan ne vaut pas autorisation de publier des données sans gouvernance validée.

### Règles d’exécution

- Aucun calendrier ou deadline n’est fixé dans ce plan. L’ordre est dicté par les dépendances, les décisions et les critères de sortie.
- Ne pas inventer de contenu, d’organisation, de pays actif, de statistique, de résultat de collecte ou de succès d’envoi.
- Aucune réutilisation ou publication de contenu tiers sans droits, provenance et validations applicables. Les contenus de lancement sont saisis ou importés manuellement puis validés ; les fixtures restent isolées aux tests.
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
| Marché Q-01 | Le Maroc est confirmé comme marché de départ par le porteur le 11 décembre 2026. | `MA` reste le seul pays de départ actif. Cette décision n’ouvre pas la publication des fiches d’annuaire, qui demeure désactivée par défaut. |
| Langues Q-18 | Français, anglais et arabe visés pour le lancement. | Prévoir les trois locales ; vérifier traduction de l’interface et contenu CMS dans chacune. Une locale sans traduction ne doit pas recevoir un contenu présenté à tort comme traduit. |
| Personas Q-03/Q-04 | Décision de garder les parcours génériques et de différer la définition de P8/P7. | Q-03 n’est pas close : le référentiel demande 2 ou 3 personas prioritaires. Pas de personnalisation, segmentation ou promesse de parcours par persona avant clarification. |
| Contenus et imports | Alimentation initiale manuelle, avec validation éditoriale et gouvernance des données. | Toute connexion au projet de collecte est un jalon distinct, défini par contrat ; aucun collecteur n’est développé dans ce dépôt. |
| Accès, comptes et annuaire | Lecture publique par défaut ; compte privé pour profil et actions ; revendication avec adresse vérifiée, preuve et revue ; publication réservée au staff habilité. | La [politique d’accès approuvée](../01-produit/politique-acces-public-et-comptes.md) fixe les droits. Textes, conservation, procédures de revue, autorisations des fiches et habilitations techniques restent à mettre en œuvre avant activation. |
| Données codées en dur | Aucune nouvelle donnée métier codée en dur ; valeurs provisoires dynamiques uniquement. | Inventaire et dette existante suivis au §3.3, sans réécrire les migrations historiques. |

### 2.2 Décisions qui restent des portes de validation

Ces décisions ne doivent pas être devinées par l’implémentation. Le plan peut avancer sur les composants configurables et les états vides, mais les fonctions dépendantes restent fermées jusqu’à décision et preuve.

| Décision | État observé | Bloque ou conditionne |
|---|---|---|
| Q-03/Q-04 — personas | Définition différée par décision du porteur ; P8 reste à définir, P7 à confirmer et le choix de 2–3 profils manque. | Aucun blocage pour les parcours génériques ; profils, personnalisation, segmentation newsletter et décisions d’acquisition restent bloqués. |
| Q-07 — réutilisation et publication des contenus tiers | Ouvert ; avis compétent nécessaire. | Toute réutilisation ou publication de contenu tiers, y compris via import manuel ou intégration externe. |
| Q-02 — capacité et cadence éditoriales | Ouvert ; hypothèse hebdomadaire dans l’ADR 0015, non confirmée. | Cadence annoncée, production/réalisation de newsletter et engagement éditorial. |
| Q-05/Q-19 — financement, équipe et capacité | Ouverts. | Engagement de ressources, choix d’exploitation et approbation du lancement. |
| Q-08 — seuils de pilotage | Aucun seuil accepté. | Interprétation des indicateurs et toute porte de décision liée à des cibles. Ne pas inventer de seuil. |
| Q-21 — nom, marque et domaine | Africa-Chain est retenu comme nom du projet et du dépôt. | Nom du domaine, disponibilité juridique de la marque et validation de l’identité visuelle restent à confirmer. |
| T-04 — hébergement et transferts | ADR 0010 proposé ; avis juridique attendu. | Préproduction contenant des données personnelles et lancement public. |
| T-05 — mesure d’audience | ADR 0011 proposé ; outil non choisi. | Activation d’un outil tiers. La mesure demeure désactivée tant que domaine, configuration et avis ne sont pas validés. |
| T-06 — prestataire e-mail | ADR 0012 proposé ; aucun prestataire retenu. | E-mails externes et newsletter réels. Mailpit reste réservé au développement. |
| T-07 — IA | Recommandation ADR 0013 : aucune IA en V1.0. | Toute utilisation d’IA, même interne, attend une décision formelle et l’examen juridique requis. |
| T-08 — score public | Recommandation ADR 0014 : provenance sans score numérique public. | Tout affichage public de score attend une décision formelle ; par défaut aucun score chiffré n’est montré. |
| Mise en œuvre de la politique de données personnelles | À établir et faire valider par les personnes compétentes. | Textes d’information, conservation/suppression, demandes utilisateur, sécurité et mesure ; les règles d’accès produit sont décidées dans l’ADR 0019. |

### 2.3 Arbitrages confirmés pour organiser l’exécution (10 décembre 2026)

- **Marché :** le porteur a confirmé le Maroc comme marché de départ le 11 décembre 2026. Le taxon `MA` actif et exposé par l’API est cohérent ; les options de publication de l’annuaire restent désactivées par défaut.
- **Personas :** différer P8/P7 et conserver des parcours génériques. La personnalisation reste hors périmètre tant que Q-03/Q-04 ne sont pas résolues.
- **Recherche :** conserver l’affichage groupé CMS/annuaire, l’ordre fourni par chaque source, 20 résultats maximum par source et aucune pagination initiale. Réévaluer avec des mesures et des sources autorisées ; aucun classement commun n’est prévu à ce stade.
- **Diffusion et mesure :** elles restent dans le chemin V1.0, mais conditionnées aux décisions de capacité, consentement, prestataire et cadre légal. Ce cadrage n’autorise aucun envoi ni suivi réel.
- **Accueil/navigation :** conserver jusqu’à six réglementations les plus récentes ; ajouter une rubrique Actualités en V1.0 avec un type Wagtail `NewsPage` pour les articles manuellement saisis sous l’index `StandardPage` localisé. La source et l’image ont leurs champs de provenance ; aucune collecte externe ni donnée de démonstration n’est autorisée. Les liens légaux attendent des textes et destinations approuvés.

### 2.4 Mise à jour Q-21 — nom du projet (11 décembre 2026)

Le porteur retient **Africa-Chain** comme nom du projet et du nouveau dépôt GitHub. Les références applicatives, interfaces, métadonnées, images et documentation sont alignées sur ce nom. Cette décision ne confirme pas la disponibilité d’un nom de domaine, l’enregistrement juridique d’une marque ni le design final.
- Les arbitrages ci-dessus ne ferment pas les validations juridiques, techniques ou produit listées en §2.2.

### 2.5 Décisions du porteur — marché et comptes (11 décembre 2026)

- **Q-01 :** le Maroc est confirmé comme marché de départ. Le taxon `MA` actif dans la migration et exposé par l’API est cohérent avec cette décision. Les options de publication de l’annuaire restent fermées par défaut.
- **Comptes V1 :** conserver le modèle utilisateur Django existant et les sessions Django ; les opérations navigateur passent par un relais same-origin Next.js. La connexion accepte le nom d’utilisateur ou l’e-mail. Prévoir inscription, vérification d’adresse, connexion/déconnexion, profil minimal, vérification et réinitialisation du mot de passe.
- **Garde de mise en service :** les parcours sont activables en développement/test avec Mailpit. Ils restent désactivés hors debug tant que politique de données, finalités, textes, prestataire de courrier et configuration d’exploitation ne sont pas approuvés. Aucun consentement optionnel n’est inventé ou enregistré.
- **Personas :** les comptes n’ajoutent pas de persona ni de personnalisation ; Q-03/Q-04 restent différées.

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
- Instantané historique du démarrage local (10 décembre 2026) : `directory.0001_initial` était appliquée et les endpoints observés renvoyaient zéro organisation, zéro pays et zéro taxonomie. Cet état a évolué : l’audit du 11 décembre constate le taxon `MA` actif et exposé par l’API taxonomie (voir [le rapport d’audit](audit-plan-continuite-2026-12-11.md)). Aucun enregistrement d’organisation ou de fiche d’annuaire n’a été créé.
- Contrôle navigateur ponctuel : `/fr` et `/fr/annuaire` répondent et affichent les états vides ; `/ar` expose `lang="ar"` et `dir="rtl"`. La vérification responsive ciblée des six routes fr/ar et du menu est consignée ci-dessus ; cela ne remplace pas les captures/revues sur l’ensemble des écrans, breakpoints, parcours clavier et traductions.

### 3.2 Référence Git et intégration

- Le dépôt source est `https://github.com/lma-sctech/Africa-Chain.git`. La branche de travail publiée est `main`, issue d’un commit racine initial qui ne reprend pas l’ancien historique local.
- Le checkout local doit rester propre sur `main`. Les branches locales et références distantes héritées d’anciens dépôts ne font pas partie de la référence de livraison.
- La CI doit être observée sur le SHA initial Africa-Chain. Les résultats de tests consignés plus haut proviennent du snapshot antérieur au renommage et ne certifient pas ce SHA.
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
- Veille éditoriale alimentée manuellement dans cette version ; chaque contenu et ressource doit être relu et autorisé avant publication.
- Diffusion et mesure seulement après décision de capacité, consentement, prestataire et cadre légal.
- Préparation technique et opérationnelle du lancement, suivie d’une décision humaine de Go distincte.

### Hors V1.0 ou explicitement reporté

- Collecte et traitement automatisés, qui relèvent du projet externe ; seule l’intégration ultérieure au hub peut être planifiée ici.
- Transactions de fret, marketplace ouverte, comptes d’organisation avancés, paiements ou messagerie transactionnelle.
- Fonctions V1.1/V1.2 : analyses de marché, indicateurs chiffrés publics, annuaire des solutions SI, alertes personnalisées, appels d’offres, cartographie, newsletter reçue par boîte mail, IA et score de pertinence.
- Applications mobiles natives, microservices ou moteur de recherche dédié avant déclencheur mesuré.

## 5. Feuille de route exécutable

Chaque étape a un livrable et des critères de sortie. Des travaux peuvent être parallélisés uniquement lorsque leurs dépendances sont satisfaites et que la capacité est confirmée.

### Séquence de finalisation et dépendances

La finalisation suit les portes ci-dessous, sans date cible. Les étapes A à E achèvent et valident le socle UI/API. Les jalons d’éditorial, ressources et imports manuels suivent la vision V2. Toute intégration au projet externe dépend d’un contrat séparé et ne déclenche pas la mise en œuvre d’un moteur de collecte dans ce dépôt. Les étapes ultérieures restent conditionnelles aux décisions produit, données et exploitation.

| Ordre | Étape | Dépendances d’entrée | Livrable et critère de sortie | Décideurs / responsables attendus |
|---|---|---|---|---|
| 1 | A — Intégration du travail existant | Aucun ; préserver le worktree et établir l’attribution des changements. | Lots et propriétaires identifiés ; PR isolées ; contrôles et artefacts liés à chaque SHA candidat ; revue et fusion humaines consignées. | Porteur du dépôt et reviewers. |
| 2 | B — Décisions et acceptation de l’expérience | Inventaire A ; arbitrages produit disponibles. | Spécification d’écrans/états, mapping écran–API–permissions–acceptation et validation du périmètre UI. Les parcours restent génériques ; le Maroc est le périmètre produit initial. | Porteur produit ; référents métier et linguistiques pour leurs sujets. |
| 3 | C — CMS, comptes et gouvernance | B pour les fonctions liées au produit ; décisions de données/personnelles avant tout traitement concerné. | Modèles éditoriaux et rôles testés ; administration/modération de l’annuaire ; comptes et consentements uniquement selon les règles approuvées ; migrations réversibles ; brouillons isolés de l’API publique. | Équipe technique, responsable des données et conseil juridique selon le sujet. |
| 4 | D — Parcours publics et contrats API | Critères B et contrats/socle C ; les travaux UI génériques peuvent avancer sans activer les fonctions bloquées. | Parcours CMS/annuaire/recherche intégrés, états vides/erreur explicites, navigation et liens réels, contrats documentés, aucun faux succès ni donnée métier fabriquée. | Équipe technique ; arbitrages produit au besoin. |
| 5 | E — Validation UI/API et préparation du lancement | Candidat D identifié par SHA ; environnements et fixtures maîtrisés. | Tests d’intégration et E2E, revues responsive/RTL/accessibilité, relecture linguistique et acceptation fonctionnelle/visuelle du porteur. | Porteur produit/UI et responsables QA/accessibilité/traduction. |
| 6 | F — Diffusion et mesure éventuelles | Décisions Q-02, T-05, T-06 et politique de données ; finalités, consentements et textes validés. | Newsletter et mesure seulement si retenues/configurées ; tests de consentement, désinscription, sécurité et absence de fuite. Sinon fonctions désactivées, sans envoi ni tracking réel. | Porteur produit, responsable données/juridique et responsable exploitation. |
| 7 | G — Préparation au lancement | Lots requis terminés ; T-04, avis juridiques et politiques approuvés ; risques résiduels identifiés. | Préproduction et exploitation vérifiées, procédure de migration/retour arrière, dossier Go/No-Go complet. La mise en production exige ensuite un Go humain explicite. | Porteur, responsables exploitation/sécurité et responsables juridiques. |

**Chemin critique :** A → B → C/D → E → imports éditoriaux et référentiels manuels → préparation du lancement. Une intégration externe éventuelle suit un contrat dédié. Diffusion et mesure restent soumises à leurs décisions propres.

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

- [x] Reporter les cadrages confirmés de §2.1 au registre de décisions : l’ADR 0005 porte l’addendum Q-18 (fr/en/ar visés au lancement). Le Maroc est confirmé comme périmètre produit initial ; voir la vision produit V2.
- [x] Consigner le report de Q-03/Q-04 : parcours génériques, sans personnalisation, tant que P8/P7 et les 2–3 personas prioritaires ne sont pas définis.
- [x] Réconcilier Q-01 avec le taxon `MA` actif constaté dans la migration et l’API : Maroc confirmé comme marché de départ le 11 décembre 2026 ; la publication de l’annuaire reste désactivée par défaut.
- [ ] Résoudre Q-03/Q-04 uniquement avant toute personnalisation, segmentation ou promesse de parcours par persona.
- [x] Confirmer le marché Q-01 ; la décision fixe le Maroc comme périmètre initial et ne constitue pas une autorisation de publier des contenus tiers.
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
| `/{locale}/annuaire` et `/{locale}/annuaire/{slug}` | Client Directory → endpoints liste, filtres et détail DRF. | `AllowAny`, mais données fermées par défaut ; si activées, fiches publiées/vérifiées et pays actif uniquement. | Filtres depuis l’API ; détails uniquement publics ; pagination, états vide/erreur corrects. | Présent ; administration/modération et preuve d’autorisation de publication à compléter. |
| `/api/v1/directory/claims/` | `DirectoryClaimCreateView` et formulaire localisé de revendication. | `IsAuthenticated`, adresse vérifiée exigée par la politique, et annuaire/revendications explicitement activés ; toute demande reste en attente de revue. | Anonyme ou adresse non vérifiée refusés ; route désactivée renvoie 503 ; aucun droit de modifier/publication accordé par la revendication. | Parcours frontend présent ; contrôle explicite d’adresse vérifiée côté serveur et revue métier restent à compléter/vérifier. |
| `/api/preview` → `/fr/apercu` | Route Next.js puis `/api/v2/page_preview/` avec `content_type` et `token`. | Jeton d’aperçu requis ; route `noindex`; distincte de l’API publique des pages. | Brouillon visible uniquement dans l’aperçu valide ; version publique inchangée ; jeton absent/invalide rejeté. | Présent et couvert par tests ciblés ; parcours E2E CMS à compléter. |
| `/[locale]/compte/*` et `/api/account/*` | Pages de compte et relais same-origin vers l’API Django : inscription, vérification, connexion/déconnexion, profil, récupération du mot de passe. | Cycle d’inscription/connexion accessible sans session ; profil `/me` exige une session et ne montre que les données du membre. Activation par `PUBLIC_ACCOUNTS_ENABLED`. | Lecture publique du site maintenue ; session sécurisée, vérification d’adresse, CSRF, limitation anti-abus ; aucun droit de publication membre. | Parcours technique présent en développement/test ; activation publique et validation d’exploitation restent conditionnelles. |
| Pages légales, newsletter, liste d’attente, analytics | Pas de parcours public complet retenu pour le lancement à ce stade. | Dépendent des textes, finalités, consentements, cadence, prestataire et cadre applicable. | Aucun faux succès ; rester absents ou désactivés jusqu’à décision et configuration. | Conditionnel selon §2.2 et étapes F/G. |

Cette première cartographie satisfait le repérage technique écran/API/permission ; le mapping détaillé de chaque critère d’acceptation après validation de la spécification reste à compléter.

#### État technique initial des corrections E-01 à E-21

La maquette et le plan de développement sont comparés à l’UI présente, sans recopier leurs données fictives. « Conforme » signifie que l’écart visé est absent ou corrigé dans le périmètre actuel ; cela ne vaut pas validation visuelle du porteur.

| Écart | État observé dans le projet | Suite / dépendance |
|---|---|---|
| E-01 — Marketplace / liste d’attente fret | Pas de page `/fret` ni de formulaire de liste d’attente. | Fonction conditionnelle HUB-16 en G ; décider les champs/finalités avant tout formulaire. |
| E-02 — pays et chiffres de marché | Aucune fiche d’organisation n’est préremplie. La taxonomie expose actuellement le pays `MA` ; aucun compteur « + N pays » n’est affiché. | Les filtres et libellés proviennent de l’API/DB ; toute donnée géociblée doit respecter le périmètre produit Maroc. |
| E-03 — chiffre de croissance | Aucun chiffre de marché affiché. L’accueil montre jusqu’à six fiches CMS récentes ; source/date s’affichent lorsqu’elles existent. | Décision du porteur : conserver les six plus récentes. L’API trie par `issue_date`, place les dates nulles en dernier avant la limite et ce comportement est couvert par un test de régression. |
| E-04 — Intelligence Marché | Tuile absente. | Conforme au retrait V1.0 ; garder hors périmètre jusqu’à décision V1.1. |
| E-05 — Solutions & Technologies | Tuile absente. | Conforme au retrait V1.0. |
| E-06 — notifications et cloche | Pas de cloche ni de notifications dans l’en-tête. | Conforme aux fonctions reportées ; ne pas réintroduire avant décision de version. |
| E-07 — communauté et compte | Pas de tuile communauté ; parcours de compte V1 technique présent, fermé hors DEBUG par défaut. | Périmètre décidé : profil privé minimal et actions authentifiées prévues ; pas de liste publique de membres ni de personnalisation. Textes de données et activation restent à préparer. |
| E-08 — formations | Aucun contenu de formation codé en dur. Les ressources et événements sont alimentés par CMS ; aucun filtre « formation » spécifique observé. | Rester piloté par le CMS ; n’ajouter un filtre qu’après validation de taxonomie/contenu. |
| E-09 — glossaire / Incoterms | Rubrique Glossaire dynamique présente ; aucune donnée Incoterms préchargée. | Ne pas promettre la présence d’Incoterms tant qu’un éditeur n’a pas validé et publié ces contenus. |
| E-11 — carrousel automatique | Aucun carrousel à lecture automatique. | Conforme à l’évitement du risque d’autoplay ; réévaluer seulement si un carrousel est explicitement retenu. |
| E-12 — newsletter | Pas de formulaire newsletter ni d’envoi réel. | Conditionnel à Q-02, T-06, consentements et textes validés en G. |
| E-13 — pied de page légal | Le pied de page contient la marque et la navigation, sans mentions légales, politique, contact ou « à propos ». | Décision du porteur : attendre les textes et destinations approuvés avant d’ajouter les liens ; pas de placeholders publics. |
| E-14 — langues, RTL et CSS logique | Sélecteur fr/en/ar présent ; le lint vérifie les propriétés CSS logiques ; aucun `<br>` ni propriété physique recherchée trouvé dans les sources frontend interrogées. | Conformité technique de base ; revue complète RTL, contenu et traduction reste à faire en E. |
| E-15 — entrée par persona | Accueil générique sans sélection de persona. | Conforme à la décision de différer Q-03/Q-04 ; ne pas personnaliser avant arbitrage. |
| E-16 — police tierce | Inter est fournie localement par `@fontsource-variable/inter`, importée dans `globals.css`. | Conforme à l’hébergement local de police ; confirmer le comportement dans l’image de production. |
| E-17 — navigation | La rubrique Actualités est ajoutée aux routes localisées et à la navigation ; les articles sont des `NewsPage` enfants directs d’un index `StandardPage` CMS localisé. | Modèle manuel avec image et provenance ; schéma/API/UI ajoutés sans entrée fictive. Sans index ou article publié, état vide. La page À propos attend son contenu approuvé. |
| E-18 — état visiteur/connecté | Les parcours compte et état de session sont en cours d’intégration UI. | Lecture publique sans compte ; protéger profil et revendications. Vérifier les états connecté/déconnecté et l’isolation du profil au cours des tests E2E. |
| E-19 — recherche | Recherche fonctionnelle CMS + annuaire ; libellé/placeholder correspondent à ces deux sources, résultat vide/erreur explicite. | Conforme au périmètre actuel ; qualité fr/en/ar à éprouver sur données autorisées. |
| E-20 — marque | `siteConfig` centralise le nom et le logo ; slogans/description sont en i18n ; Africa-Chain est le nom du projet retenu. | Le domaine et l’identité visuelle finale restent à valider ; le prototype n’est pas une approbation de marque. |
| E-21 — contenu de démarrage fictif | `bootstrap_demo_page` est bloquée si `DEBUG=false` ; aucune donnée métier d’annuaire n’est semée. | Garde dev/test en place ; le contenu éditorial réel dépend d’un éditeur et ne doit pas être simulé en production. |

**Sortie :** décisions impactant l’interface traçables ; parcours et critères acceptés ; éléments non décidés explicitement bloqués ou configurables.

### Étape C — Terminer le socle éditorial, comptes et gouvernance des données (L1)

- [ ] Vérifier les modèles de pages Wagtail : actualités, réglementation, ressources, glossaire, événements et pages fixes ; documenter les champs publics, locales et relations requises.
- [ ] Implémenter et tester les rôles décidés visiteur, membre, éditeur/réviseur et administrateur, ainsi que les permissions de rédaction, relecture, publication, dépublication et gestion des revendications.
- [ ] Définir avec le responsable de données/juridique la politique de confidentialité, finalités, base légale, versions de consentement, conservation, retrait, export et suppression ; ne pas inventer de texte légal.
- [ ] Finaliser le périmètre compte décidé : lecture publique sans inscription ; inscription/vérification/connexion/récupération accessibles aux visiteurs ; profil minimal privé ; actions de revendication réservées aux membres vérifiés. Aucun persona, répertoire public de membres ou droit de publication membre.
- [x] Implémenter les flux techniques de compte en développement/test : inscription, vérification d’adresse, connexion nom d’utilisateur/e-mail, session, langue préférée et réinitialisation du mot de passe. Activation hors debug désactivée ; consentements, export/suppression et mise en service attendent les règles de données approuvées.
- [ ] Vérifier la vérification d’adresse côté serveur sur toute revendication, l’accès d’un membre à ses seules demandes, la confidentialité de son profil et l’absence de données privées dans les réponses publiques.
- [ ] Définir et tester les rôles du back-office et les exigences d’accès renforcé/MFA selon le choix d’hébergement et le risque.
- [ ] Finaliser le parcours d’administration de l’annuaire : validation, publication/retrait, vérification, revue des revendications, traçabilité et gestion des doublons.
- [ ] Vérifier la réversibilité des migrations de schéma, les contraintes d’intégrité et leur compatibilité avec les données déjà présentes ; effectuer les migrations seulement sur les environnements autorisés.
- [x] Restreindre l’initialisation automatique du contenu de démonstration au développement/test : commande bloquée quand `DEBUG=false`, Compose local en mode développement et aucune exécution dans l’image de production. Test de non-exécution et tests CMS ciblés réussis.
- [ ] Définir la taxonomie dynamique nécessaire à l’UI sans données métier fabriquées ; ne charger des valeurs initiales qu’après décision et source autorisée.
- [ ] Évaluer la dette `StandardPage` et garantir la compatibilité des consommateurs ou documenter une migration explicite ; l’actualité utilise maintenant un type dédié.
- [ ] Tester aperçu, brouillon, publication/dépublication et séparation des droits : l’API publique ne doit jamais exposer un brouillon ; l’aperçu exige un jeton valide et n’affecte pas la version publique.

**Sortie :** édition et administration utilisables avec permissions testées ; données personnelles gouvernées ; aucun contenu de démonstration en production ; aucun brouillon public.

### Étape D — Achever l’UI publique et les contrats CMS/API

- [ ] Finaliser l’accueil selon la spécification validée : contenu CMS réel ou états vides honnêtes, navigation utile, recherche réellement branchée et accès V1.0.
- [x] Aligner le libellé et le placeholder de recherche de l’accueil en fr/en/ar sur les sources réellement couvertes (CMS et annuaire), sans promettre des catégories non encore disponibles.
- [ ] Compléter listes, détails, filtres et pagination des rubriques retenues (Actualités, réglementation, ressources, glossaire, agenda), sans liens décoratifs ni destinations fictives.
- [x] Ajouter un filtre de thème alimenté par la taxonomie API aux listes CMS et préserver le filtre dans la pagination ; tests frontend et API ciblés ajoutés.
- [x] Compléter l’annuaire : routes de liste/détail, labels fr/en/ar, filtres issus de l’API, états vide/erreur, pagination et navigation ; tests frontend/backend réussis. L’API reste fermée par défaut et la base sans fiches métier.
- [x] Brancher la recherche sur les API CMS et annuaire existantes, en parallèle et par groupes de résultats ; chacune conserve ses règles de publication. Les listes sont limitées à 20 résultats par source ; l’état vide et l’indisponibilité sont affichés, sans présenter des résultats partiels comme complets. Tests unitaires ciblés réussis.
- [x] Relier le détail d’une fiche d’annuaire au formulaire de revendication authentifié ; les réponses d’indisponibilité/refus/conflit restent explicites et aucun succès n’est annoncé sans création effective.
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

**Sortie :** parcours publics V1.0 navigables avec API/CMS réel ou états vides explicites ; aucun besoin de données importées pour comprendre ou tester l’interface.

### Étape E — Vérifier l’UI/API et préparer le lancement

- [ ] Ajouter et exécuter des tests d’intégration/API pour les réponses publiées, locales, pagination, filtres, erreurs, permissions, brouillons et aperçu.
- [x] Renforcer les tests API annuaire avec pagination stable/total et permission de revendication authentifiée (requête anonyme refusée), en utilisant des fixtures de test ; 10 tests annuaire passent. Les validations CMS locale, brouillon et aperçu sont suivies séparément ci-dessus ; une intégration exhaustive reste à faire.
- [ ] Ajouter des parcours E2E pour accueil, recherche, langues, détail, annuaire vide, annuaire alimenté par fixture de test, connexion et aperçu.
- [x] Ajouter et exécuter les E2E navigateur du compte : inscription, vérification via Mailpit, connexion e-mail/identifiant, préférence de langue persistée, déconnexion et réinitialisation. Le contrôle axe de la page de connexion arabe passe sans violation ; les autres parcours et l’acceptation complète restent à couvrir.
- [ ] Vérifier visuellement les écrans aux largeurs mobile étroite, tablette et bureau ; corriger débordements et hiérarchie visuelle.
- [x] Effectuer un contrôle de débordement et d’accès au menu sur accueil, annuaire et recherche en fr/ar à 375, 768 et 1280 px : aucun débordement détecté ; menu mobile ouvrable au clavier. Contrôle de fumée seulement, distinct de la revue visuelle et accessibilité complètes.
- [x] Vérifier le lien d’évitement et la soumission clavier de la recherche d’annuaire en fr/ar ; focus `#contenu`, labels reliés et état sans résultat confirmé. Cela ne remplace pas l’audit d’accessibilité complet.
- [ ] Vérifier RTL arabe dans navigation, recherche, filtres, pagination, formulaires, icônes directionnelles et alertes.
- [ ] Parcourir au clavier et avec technologies d’assistance les parcours principaux ; vérifier focus, lien d’évitement, labels, annonces d’état, contrastes et mouvement réduit.
- [ ] Faire relire les textes UI français, anglais et arabe par des personnes compétentes ; consigner les écarts et corrections.
- [x] Traiter l’avertissement `no-img-element` du logo par une décision documentée, sans refonte ni dépendance injustifiée : logo encore absent (`siteConfig.logo === null`), placeholder conservé et règle ESLint désactivée uniquement sur cette balise avec justification ; `npm run lint` passe.
- [ ] Faire relire le résultat fonctionnel et visuel par le porteur ; consigner son acceptation ou les réserves.
- [ ] Consigner l’acceptation UI/API du porteur et les réserves restantes avant publication des rubriques et ouverture des fonctions de lancement.

**Sortie :** UI et socle backend acceptés ; preuves locales et CI liées au même candidat ; réserves visibles.

### Intégration future avec le projet de collecte — hors plan d’implémentation de ce dépôt

Aucun collecteur, pipeline d’ingestion ou traitement automatisé n’est à développer dans Africa-Chain. Si l’intégration est priorisée ultérieurement, son travail fera l’objet d’un cadrage et d’un plan dédiés ; le contrat devra couvrir les données, identifiants, provenance, droits, validation éditoriale, mises à jour/retraits, sécurité et reprise sur erreur.

### Étape F — Recherche, diffusion et mesure (L3/L4)

- [ ] Après définition du contrat d’intégration externe, décider si et comment les contenus fournis par l’autre projet doivent être indexés ; l’UI agrège déjà les pages CMS et l’annuaire sans moteur dédié.
- [ ] Vérifier la qualité de recherche pour fr/en/ar et définir les limites connues ; ne pas introduire de moteur externe avant un besoin mesuré.
- [ ] Implémenter newsletters seulement après décision Q-02, validation des textes/consentements, sélection de T-06 et configuration d’envoi contrôlée.
- [ ] Implémenter abonnements, segments autorisés, consentement versionné, confirmation, désinscription et journal d’audit ; Mailpit demeure le seul destinataire de test local.
- [ ] Ajouter la liste d’attente HUB-16 après décision produit sur les champs nécessaires et leur finalité ; aucun engagement de transport ou transaction n’est suggéré.
- [ ] Construire les indicateurs métier à partir d’événements définis et validés ; Q-08 reste sans seuil par défaut et le tableau ne présente pas d’objectifs inventés.
- [ ] N’activer une mesure d’audience qu’après décision T-05, analyse des données et configuration explicitement fournie ; sans configuration, le script ne se charge pas.
- [ ] Tester consentement, export/suppression, fréquence réelle, erreurs de prestataire, désinscription, sécurité anti-abus et absence de fuite de données.

**Sortie :** diffusion et mesure réelles seulement si leurs décisions et prérequis sont satisfaits ; sinon fonctions fermées ou informatives, sans simulation de succès.

### Étape G — Préparation au lancement et exploitation (L5)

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
- Tests adaptés au risque : pytest pour règles métier/API, Vitest pour logique/composants et E2E pour parcours.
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
| Importer ou publier des informations sans provenance, droits ou validation. | Validation humaine et gouvernance des données avant import/publication ; tout flux externe doit respecter le contrat d’intégration. |
| Étendre sans validation le périmètre produit ou créer une personnalisation par persona. | Respecter le périmètre Maroc confirmé ; conserver des parcours génériques et n’activer une extension qu’après arbitrage explicite. |
| Construire une UI dépendant de données inexistantes. | États vides/erreur, API testée et fixtures uniquement dans les tests ; aucun faux chiffre ou contenu. |
| P8 est choisi seul mais non défini et Q-03 requiert 2–3 personas. | Garder la personnalisation bloquée ; obtenir la définition de P8, les autres priorités et le statut de P7. |
| Appeler une page de démonstration automatiquement en production. | Isoler la commande de bootstrap et vérifier le comportement d’image/environnement avant déploiement. |
| Données sensibles ou jetons transmis à Sentry, logs ou outils tiers. | Minimisation, filtrage, revue des captures, tests de configuration et secrets hors dépôt. |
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
