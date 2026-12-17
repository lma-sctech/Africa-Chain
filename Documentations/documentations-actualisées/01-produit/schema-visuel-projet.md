# Brief visuel — cartographie du projet Africa-Chain

**Usage :** brief à transmettre à une IA de génération d’image ou à un graphiste pour produire une infographie de référence.
**Base documentaire :** vision produit V2, politique d’accès, ADR 0018/0019, plan de continuité et architecture observée du dépôt.
**Date du cadrage :** 16 décembre 2026.
**Statut :** représentation du projet et de son avancement ; ce document ne vaut ni validation de mise en production ni preuve supplémentaire de fonctionnement.

## 1. Message principal à faire comprendre

**Africa-Chain est un hub marocain de veille éditoriale, de connaissances et de ressources en supply chain.** Son objectif est d’aider ses publics à trouver et comprendre des contenus utiles. Le nom public unique est Africa-Chain.

La collecte et le traitement automatisés sont la responsabilité d’un projet distinct. Africa-Chain reçoit aujourd’hui des contenus éditoriaux saisis et validés et des données importées manuellement. Une connexion future entre les deux projets exigera un contrat d’échange et une validation humaine avant publication.

Le Maroc est le seul périmètre produit de la première version. L’Afrique et l’international apparaissent comme contexte éditorial, sans laisser croire à une couverture produit ou d’annuaire multi-pays.

## 2. Composition recommandée de l’infographie

Créer une infographie horizontale en format paysage, lisible sur écran et imprimable. Organiser l’image en quatre zones reliées de gauche à droite, avec une frise de progression en bas.

### Zone A — Publics et mission

À gauche, représenter les publics sans hiérarchie artificielle :

- professionnels de la supply chain ;
- entreprises et organisations ;
- étudiants ;
- enseignants, chercheurs et experts.

Les parcours de première version restent génériques. Ne pas dessiner de segmentation par profil, de recommandations personnalisées ou de comptes requis pour lire le contenu.

À côté des publics, placer la mission : **« trouver, comprendre et utiliser des connaissances et ressources supply chain »**.

### Zone B — Hub Africa-Chain et ses rubriques

Au centre, mettre un grand bloc **AFRICA-CHAIN — HUB SUPPLY CHAIN**. À l’intérieur, distinguer les rubriques et fonctions produit :

1. Veille éditoriale et analyses
2. Connaissances et glossaire
3. Outils
4. Innovations
5. Bibliothèque de ressources
6. Experts
7. Carrière
8. Données
9. Annuaire

Ces neuf éléments décrivent la vision cible. Les mettre dans un cadre intitulé **« vision produit »**, sans les présenter comme tous livrés en V1.

Faire ressortir dans un sous-cadre **« première version — priorité de réalisation »** :

1. Socle UI/API et rubriques CMS
2. Premières rubriques éditoriales, saisies et validées par l’équipe
3. Ressources téléchargeables avec provenance et droits vérifiés
4. Import manuel du glossaire fourni par le porteur
5. Import manuel des données initiales de l’annuaire fournies par le porteur
6. Comptes et fonctions d’annuaire, après validation de leur gouvernance

Ne pas inventer de dates ou de pourcentages d’avancement.

### Zone C — Architecture technique présente dans le dépôt

À droite du hub ou sous celui-ci, présenter une vue simplifiée de l’architecture. Garder les libellés courts :

- **Frontend :** Next.js, React, TypeScript, routes localisées en français, anglais et arabe ; arabe RTL.
- **API et CMS :** Django / Wagtail headless pour les pages éditoriales ; Django REST Framework pour l’annuaire et les fonctions de compte.
- **Données :** PostgreSQL.
- **Tâches et services locaux :** Redis et Celery configurés ; ne pas les représenter comme un moteur de collecte opérationnel.
- **Administration :** interface Wagtail pour l’édition et l’administration du contenu.

Flux internes à dessiner :

1. Lecteur → Frontend Next.js.
2. Frontend → API Wagtail pour les pages et contenus CMS.
3. Frontend → API DRF pour l’annuaire et les comptes.
4. CMS et API → PostgreSQL.
5. Éditeur → administration Wagtail → publication validée → API/CMS → frontend.

L’authentification et les données personnelles sont des parcours à gouverner. Les parcours de compte existent techniquement dans le code, mais leur activation publique n’est pas acquise.

Règle d’accès à rendre visible : la lecture reste publique ; le compte protège le profil privé et les revendications. Une revendication exige adresse vérifiée, preuve et revue ; un compte ne permet pas de publier ou modifier une fiche. Les détails sont dans la [politique d’accès](politique-acces-public-et-comptes.md).

### Zone D — Projet externe et frontière de responsabilité

Séparer nettement les deux projets par un trait vertical ou un cadre hors du bloc Africa-Chain :

- **Projet externe — collecte et traitement automatisés** : collecte, normalisation et préparation des informations. Ce projet n’est pas contenu dans le dépôt Africa-Chain.
- **Africa-Chain — hub, édition, import et publication** : reçoit des éléments sélectionnés, les fait vérifier et décide de leur présentation/publication.

Tracer entre eux une flèche pointillée à double sens, nommée **« intégration future — contrat à définir »**. Ajouter sous la flèche : **schéma et identifiants · provenance et droits · validation · mises à jour et retraits · sécurité et erreurs**.

Ne pas dessiner de collecteur, crawler, pipeline automatisé ou publication automatique à l’intérieur du cadre Africa-Chain.

## 3. Frise d’avancement à représenter

Utiliser les libellés de statut et symboles suivants. La couleur seule ne doit jamais porter l’information.

| Code | Couleur suggérée | Symbole / motif | Signification |
|---|---|---|---|
| **IMPLÉMENTÉ — à valider** | Bleu `#2878B5` | Carré plein + `●` | Une base technique ou un parcours existe dans le code, mais son acceptation complète ou son ouverture n’est pas démontrée. |
| **EN COURS / À TERMINER** | Ambre `#E6A23C` | Demi-cercle ou hachures + `◐` | Travail restant avant la sortie du jalon. |
| **PLANIFIÉ — V1** | Violet `#7656A5` | Contour + `○` | Fonction prévue dans l’ordre de réalisation, sans preuve qu’elle soit terminée. |
| **CIBLE ULTÉRIEURE** | Gris `#78808A` | Pointillé + `◇` | Élément de vision cible sans engagement de livraison dans le premier lancement. |
| **PROJET EXTERNE** | Gris foncé `#424B57` | Cadre séparé + `↗` | Responsabilité qui ne relève pas du dépôt Africa-Chain. |
| **PORTE DE GOUVERNANCE** | Rouge doux `#C94C4C` | Losange + `!` | Décision ou règle nécessaire avant activation/publication ; ne pas colorer la fonction comme terminée. |

### Étapes de la frise

Présenter les étapes suivantes dans l’ordre, sans date calendaire :

1. **Socle UI/API** — base technique présente ; validation fonctionnelle, visuelle, accessibilité et CI encore à compléter selon le plan.
2. **Rubriques éditoriales** — structures CMS et parcours en place en partie ; premiers contenus réels à saisir et valider.
3. **Ressources téléchargeables** — prévu au lancement ; vérifier les fichiers, droits, provenance et métadonnées avant publication.
4. **Glossaire** — modèle CMS disponible ; dictionnaire ASCM fourni sous `Documentations/Glossaire/`, à traiter comme source reçue, non comme contenu importé ou autorisé à republier. Import manuel, qualification, provenance, droits et choix d’extraits restent à valider.
5. **Annuaire** — modèles/API/parcours présents ; données réelles à fournir et importer manuellement ; publication et revendications fermées par défaut jusqu’à gouvernance validée.
6. **Comptes** — parcours techniques présents en environnement de développement/test ; ouverture publique conditionnée par règles de confidentialité, sécurité et exploitation.
7. **Intégration au projet externe** — ultérieure ; contrat de données et de gouvernance à définir.
8. **Autres capacités de la vision** — outils, innovations, experts, carrière et données : cible produit à séquencer après retour d’usage et cadrage propre.

Le jalon **« prêt pour lancement public »** doit apparaître après les portes de contenu, droits, gouvernance des comptes/annuaire, sécurité, qualité et décision humaine. Ne pas le cocher ni le représenter comme atteint.

## 4. Territoire et langues

- **Périmètre produit V1 : Maroc seulement.** Utiliser un accent visuel discret sur le Maroc.
- **Afrique et international :** contexte éditorial et mise en perspective, sans aplats suggérant une couverture active de l’annuaire.
- **Langues visées :** français, anglais et arabe, avec prise en charge RTL. La disponibilité de routes traduites ne signifie pas que tous les contenus sont traduits ou relus.

## 5. Direction artistique et lisibilité

- Style : infographie stratégique et technique sobre, claire, contemporaine, orientée supply chain et connaissance.
- Palette principale : bleu profond pour Africa-Chain, turquoise pour les flux d’information, gris clair pour l’infrastructure, avec la palette de statut de la section 3.
- Utiliser des icônes simples : public, article, livre/glossaire, téléchargement, annuaire, compte, base de données, CMS, navigateur, échange externe et validation éditoriale.
- Garder les flèches lisibles et nommer chaque flux. Utiliser des traits pleins pour les flux internes existants et pointillés pour les intégrations futures ou externes.
- Ajouter une légende visible, un titre et une date de cadrage. Prioriser la lisibilité des textes plutôt que la décoration.
- Prévoir une version grand format paysage, par exemple 16:9 ou A3 horizontal. Le schéma doit rester compréhensible en zoom sans texte microscopique.
- Éviter les logos de marques tierces non nécessaires, les cartes de chaleur trompeuses, les métriques fictives et les indicateurs de progression non mesurés.

## 6. Interdits de représentation

Ne pas laisser entendre que :

- Africa-Chain est lui-même le collecteur d’informations ;
- les neuf capacités cibles sont déjà toutes livrées ;
- un annuaire de professionnels ou d’organisations a déjà été importé ou est publiquement ouvert ;
- le dictionnaire ASCM est déjà intégré, entièrement traduit, libre de droits ou prêt à republier ;
- les comptes sont ouverts au public ou que la gouvernance des données est terminée ;
- le produit couvre actuellement toute l’Afrique ;
- les pages CMS, ressources ou contenus disposent déjà d’un volume, d’une cadence ou d’une audience mesurés ;
- la présence de Redis/Celery signifie que la collecte est opérationnelle ;
- le projet est prêt à être lancé publiquement.

## 7. Prompt prêt à copier dans un générateur d’image

> Crée une infographie stratégique et technique en français, paysage 16:9 ou A3 horizontal, intitulée « AFRICA-CHAIN — vision, architecture et avancement ». Elle représente un hub marocain de veille éditoriale, de connaissances et de ressources en supply chain. Le nom public est uniquement Africa-Chain. Organise le schéma en quatre zones reliées : (1) publics génériques et mission ; (2) hub central avec les neuf capacités cible — veille et analyses, connaissances/glossaire, outils, innovations, bibliothèque de ressources, experts, carrière, données, annuaire — en les distinguant clairement des fonctions de lancement ; (3) architecture présente dans le dépôt : frontend Next.js/React/TypeScript localisé fr/en/ar avec arabe RTL, API/CMS Django-Wagtail, API DRF, PostgreSQL, administration Wagtail, Redis/Celery configurés ; (4) projet externe séparé chargé de la collecte et du traitement automatisés, relié par une flèche pointillée « intégration future — contrat à définir ». Dans Africa-Chain, montre des contenus saisis/validés et des imports manuels, jamais un crawler ou un pipeline de collecte. Ajoute une frise sans dates : socle UI/API, premières rubriques éditoriales, ressources téléchargeables, import manuel du glossaire ASCM, import manuel de l’annuaire, gouvernance et ouverture des comptes/annuaire, intégration externe ultérieure, puis extension des capacités. Utilise une légende avec couleurs et symboles : bleu `#2878B5` implémenté mais à valider (`●`), ambre `#E6A23C` en cours (`◐`), violet `#7656A5` planifié V1 (`○`), gris `#78808A` cible ultérieure (`◇`), gris foncé `#424B57` projet externe, rouge doux `#C94C4C` porte de gouvernance (`!`). Le Maroc est le seul périmètre produit V1 ; l’Afrique et l’international sont uniquement une mise en perspective éditoriale. La lecture est publique sans compte. Le profil est privé, et déposer une revendication exige un compte à adresse vérifiée, des preuves et une revue humaine ; se connecter ne donne pas le droit de modifier ou publier une fiche. L’annuaire public affiche seulement les organisations vérifiées, approuvées et autorisées ; son ouverture attend l’import qualifié et les contrôles de gouvernance. Le dictionnaire ASCM fourni est une source reçue à qualifier, pas un glossaire importé ou dont les droits de republication seraient établis. Ne crée aucune statistique, date, jauge, audience, contenu ou pourcentage fictif. Utilise des flèches internes pleines, des lignes pointillées pour les flux futurs, une typographie nette, une palette sobre bleu profond/turquoise/gris, des icônes cohérentes et une légende lisible. N’indique pas que le lancement public est atteint. Vérifie l’orthographe exacte des libellés français et privilégie la lisibilité à la décoration.

## 8. Références de vérification

- [Vision produit et feuille de route V2](vision-et-feuille-de-route-v2.md)
- [Architecture actuelle et données observées](../02-architecture/architecture-et-donnees.md)
- [Plan de continuité UI et socle backend](../05-suivi/PLAN_CONTINUITE_UI_SOCLE_BACKEND.md)
- [ADR 0018 — Frontière Africa-Chain / projet de collecte](../04-decisions/adr/0018-frontiere-projet-collecte.md)
- [ADR 0019 — Accès public, comptes et annuaire](../04-decisions/adr/0019-politique-acces-public-comptes.md)
- [Politique d’accès public et comptes](politique-acces-public-et-comptes.md)
- [Politique éditoriale de provenance et de sources](../06-referentiels/veille-et-sources.md)
- Source glossary fournie : `Documentations/Glossaire/ASCM Dictionary 20th Edition - French.md` (à qualifier et gouverner avant import/publication).
