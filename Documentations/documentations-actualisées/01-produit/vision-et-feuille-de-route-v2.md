# Africa-Chain — vision produit et feuille de route V2

**Statut :** cadrage produit de référence, consolidé le 16 décembre 2026 à partir des réponses du propriétaire du projet et des documents existants.
**Portée :** vision et séquencement produit. Ce document ne décrit pas l’état technique livré ; consulter l’architecture observée et le plan de continuité pour cela.

## 1. Décisions de ligne directrice

| Sujet | Décision retenue | Conséquence |
|---|---|---|
| Nom public | **Africa-Chain** est le nom public unique. | SC-Hub est une documentation source/conceptuelle, pas une marque publique parallèle. |
| Proposition produit | Hub de veille, de connaissance et de ressources en supply chain. | Les contenus et services s’organisent autour de l’accès à l’information utile et à sa mise en contexte. |
| Périmètre géographique V1 | Le Maroc est le seul périmètre produit initial. | Afrique et international sont des angles de contexte éditorial, sans extension automatique des données ou de l’annuaire. |
| Publics | Les publics cités dans les sources restent pertinents. La conception de lancement reste générique ; la priorité entre segments n’est pas encore précisée. | Pas de comptes, permissions ou parcours personnalisés par persona sans décision ultérieure. |
| Capacités de la vision cible | Veille et analyses, connaissances, outils, innovations, bibliothèque de ressources, experts, carrière, données et annuaire. | Cette liste exprime la vision globale ; les jalons ci-dessous déterminent ce qui entre réellement dans le lancement. |
| Collecte | Hors du périmètre de ce dépôt. Un projet distinct collecte et traite l’information. | Africa-Chain reçoit/importera des contenus ou données validés et se concentre sur le hub, l’édition, la structuration, la publication et l’expérience utilisateur. |
| Accès | Lecture publique par défaut ; connexion requise pour les actions liées à un compte, des données personnelles ou une revendication. | Pas de compte obligatoire pour lire. La connexion n’accorde pas de droit de modifier ou publier une fiche. |
| Comptes et annuaire | Fonctions prévues au lancement selon la [politique d’accès](politique-acces-public-et-comptes.md). | Comptes personnels privés ; annuaire public limité aux organisations vérifiées, approuvées et autorisées. Revendication avec compte vérifié, preuve et revue humaine. |

## 2. Mission et proposition de valeur

Africa-Chain aide les professionnels et organisations de la supply chain à trouver, comprendre et utiliser des informations, connaissances, outils et ressources fiables, avec une première couverture produit centrée sur le Maroc.

Le produit est un hub éditorial et documentaire. Il n’est pas le système qui explore les sources externes ou automatise leur collecte. Le projet de collecte distinct pourra alimenter le hub ultérieurement, selon un contrat d’échange qui reste à définir.

## 3. Périmètre fonctionnel

### Première version et lancement

Le lancement suit cet ordre :

1. **Achever et valider le socle UI/API** déjà engagé : parcours principaux, CMS, API et intégration front/back.
2. **Publier les premières rubriques éditoriales** avec une alimentation manuelle et une validation éditoriale humaine.
3. **Ajouter des ressources téléchargeables** avec provenance, droits d’usage, langue et métadonnées vérifiés avant publication.
4. **Importer le glossaire et les données d’annuaire fournis par le propriétaire du projet**, après vérification de leur format, provenance, qualité, droits et règles de publication.
5. **Ouvrir les comptes et l’annuaire** quand les critères d’activation de la [politique d’accès](politique-acces-public-et-comptes.md) sont satisfaits.

La lecture des contenus publiés reste publique. Au lancement, le compte sert au profil privé minimal et aux actions de revendication prévues ; il ne crée ni personnalisation par persona, ni répertoire public de membres, ni droit de publication autonome. L’inscription, la connexion et la récupération de compte sont accessibles aux visiteurs non connectés.

### Vision cible, au-delà du premier lancement

Les neuf capacités citées sont la direction générale du produit. Elles seront livrées par incréments, en fonction de l’usage observé et de la capacité de réalisation. Aucune date ni promesse de livraison n’est fixée dans ce document pour les fonctions qui ne figurent pas dans les cinq étapes de lancement.

Les outils, l’innovation, les experts, la carrière et les données pourront devenir des rubriques ou services distincts. Leur modèle éditorial, leurs données et leurs exigences d’exploitation devront être cadrés avant réalisation.

## 4. Frontière avec le projet de collecte

### Responsabilités d’Africa-Chain

- structurer et publier les rubriques du hub ;
- gérer la qualité éditoriale, les sources affichées, les langues et les métadonnées ;
- administrer le glossaire et l’annuaire, y compris les corrections et retraits ;
- présenter des ressources et contenus utilisables dans l’expérience du site ;
- contrôler les rôles, validations et états de publication dans son périmètre.

### Responsabilités du projet externe

- découvrir et collecter l’information depuis ses sources ;
- traiter, normaliser, dédupliquer ou enrichir cette information selon son propre périmètre ;
- fournir à Africa-Chain des éléments importables ou intégrables, sans publier directement dans le hub en contournant sa gouvernance éditoriale.

### Condition préalable à l’intégration

L’intégration n’est pas définie par la seule présence d’une API ou d’un worker dans ce dépôt. Avant de la développer, les deux projets devront convenir d’un contrat précisant au minimum : schéma et identifiants stables, provenance et droits, état de validation, langues, création/mise à jour/retrait, gestion des doublons, authentification, journalisation, erreurs et reprise. Jusqu’à cet accord, les imports restent manuels et sous contrôle éditorial.

## 5. Jalons et critères de sortie

Les jalons sont ordonnés, sans calendrier artificiel. Le passage au suivant se fait sur preuves de fonctionnement et décisions de gouvernance.

| Jalon | Résultat attendu | Critère de sortie |
|---|---|---|
| **J0 — Socle UI/API** | Les parcours UI principaux et leurs échanges CMS/API sont cohérents et validés. | Parcours prévus navigables, erreurs et états vides traités, contrat API documenté, contrôles de qualité du dépôt au vert. |
| **J1 — Rubriques éditoriales** | Premiers contenus publiés manuellement dans les rubriques de lancement. | Circuit auteur/relecture/publication défini ; provenance, langue et date vérifiables ; affichage cohérent sur les langues retenues. |
| **J2 — Ressources** | Documents téléchargeables consultables avec métadonnées utiles. | Droits, source, format, langue, accessibilité minimale et procédure de retrait vérifiés pour chaque ressource publiée. |
| **J3 — Référentiels importés** | Glossaire et données initiales d’annuaire importés depuis les fichiers remis par le propriétaire. | Format validé, provenance et base de publication documentées, import reproductible ou contrôlé, échantillon relu, doublons et erreurs traités. |
| **J4 — Comptes et annuaire ouverts** | Les fonctions d’annuaire et de compte retenues sont activées pour les utilisateurs concernés. | Politique d’accès respectée dans le code, modération et demandes de correction/retrait opérationnelles, textes de données et paramètres de sécurité prêts. |
| **J5 — Intégration externe** | Le projet de collecte alimente le hub selon un contrat convenu. | Contrat d’intégration signé par les responsables des deux périmètres ; tests de bout en bout, reprises, droits, modération et retrait vérifiés. Ce jalon est postérieur au lancement manuel, sauf décision contraire. |
| **J6 — Extension de la vision** | Capacités supplémentaires livrées par incréments. | Pour chaque capacité, besoin utilisateur, responsable des données, modèle de contenu, coût d’exploitation et critères de succès définis avant engagement. |

Les seuils quantitatifs d’audience, de contenu ou de conversion ne sont pas fixés ici : aucune base de mesure ni cible validée n’a été fournie. Ils pourront être décidés après définition des événements, des règles de confidentialité et d’une période de référence.

## 6. Politique d’accès et conditions d’ouverture

La règle produit est décidée : la lecture est publique par défaut ; l’authentification sert à protéger les données personnelles et les actions qui créent ou modifient des données. La connexion ne confère jamais à elle seule un droit de gestion ou de publication. Les règles détaillées et leur traduction technique figurent dans la [politique d’accès public et comptes](politique-acces-public-et-comptes.md).

Avant activation publique, restent à réaliser ou à valider : textes de confidentialité, conservation et suppression des comptes, critères opérationnels de vérification et de revendication, habilitations de modération, preuves d’autorisation pour les fiches, informations affichables, sécurité/exploitation et revue juridique compétente lorsque nécessaire. Ces tâches mettent en œuvre la politique ; elles ne rouvrent pas le principe d’accès public sans compte.

## 7. Décisions prudentes retenues pour les sujets laissés à arbitrage

Les choix suivants servent de base de travail pour éviter d’élargir ou de monétiser prématurément le produit :

1. **Pas de collecte dans Africa-Chain V1.** Les contenus y sont rédigés ou importés avec validation humaine ; le projet externe reste séparé.
2. **Pas de date de lancement ni d’objectif chiffré inventé.** Les jalons reposent sur des critères de sortie vérifiables ; les indicateurs seront définis avec leur méthode de mesure et leurs règles de confidentialité.
3. **Pas de monétisation ni de contenus sponsorisés dans le lancement.** Toute évolution commerciale fera l’objet d’une décision séparée et de règles protégeant l’indépendance éditoriale.
4. **Pas de personnalisation par persona au lancement.** Les contenus restent accessibles par rubriques et besoins ; une priorité d’audience pourra être décidée sur la base des usages et des retours.
5. **L’annuaire est public uniquement pour les fiches vérifiées, approuvées et autorisées.** L’import seul ne vaut ni autorisation ni publication ; les champs visibles sont limités à ceux validés.

## 8. Sujets encore ouverts

Les réponses reçues ne fixent pas encore :

- les deux ou trois segments d’audience prioritaires, si un ordre de priorité est nécessaire ;
- les textes et durées de conservation/suppression des données de compte, les preuves acceptées et délais opératoires pour les demandes de revendication/correction/retrait, ainsi que les habilitations techniques des réviseurs ;
- les rubriques éditoriales exactes de la première publication et leur cadence ;
- le format concret des fichiers de glossaire et d’annuaire à importer ;
- le contrat technique et opérationnel entre le hub et le projet externe ;
- les indicateurs de succès et les objectifs quantifiés ;
- les éventuels modèles de revenus après validation de l’usage.

Ces sujets ne bloquent pas la poursuite du socle UI/API et du cadrage des contenus initiaux. Les règles de gouvernance et les droits sur les données sont toutefois des prérequis à leur mise en ligne et à l’ouverture publique des comptes/annuaire.

## 9. Références

- [Ligne directrice produit](ligne-directrice.md)
- [Politique d’accès public et comptes](politique-acces-public-et-comptes.md)
- [Plan de continuité UI et socle backend](../05-suivi/PLAN_CONTINUITE_UI_SOCLE_BACKEND.md)
- [Architecture actuelle et données observées](../02-architecture/architecture-et-donnees.md)
- [Contrat API Wagtail](../03-contrats/api-wagtail-headless.md)
- [Registre des décisions d’architecture](../04-decisions/adr/README.md)
 - [ADR 0018 — Frontière Africa-Chain / projet de collecte](../04-decisions/adr/0018-frontiere-projet-collecte.md)
- [ADR 0019 — Accès public, comptes et annuaire](../04-decisions/adr/0019-politique-acces-public-comptes.md)
