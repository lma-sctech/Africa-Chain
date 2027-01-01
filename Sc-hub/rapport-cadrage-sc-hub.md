# SC-Hub — Cadrage produit, architecture et feuille de route

**30 décembre 2026 · Document de travail pour le porteur du projet et l’équipe de développement**

## 1. Décision produit

**La première version de SC-Hub doit permettre à une équipe interne de piloter des collectes sur le serveur et de consulter les dernières données valides de 100 sources.** Le premier corpus vise le Maroc en français et en arabe. L’anglais suivra. La version suivante pourra relier les publications en dossiers d’événements et signaler les convergences ou les divergences entre médias.

Avant de clôturer une campagne, l’opérateur doit pouvoir répondre à quatre questions. Quelles sources ont été traitées ? Quelles données sont nouvelles ou ont changé ? Quelles informations sont encore valides mais anciennes ? Que faut-il reprendre ou vérifier ? Ce sont les critères de valeur de la V1.

### Arbitrages confirmés par le porteur

| Sujet | Décision | Conséquence |
|---|---|---|
| Utilisateurs | Équipe interne, interface privée de pilotage et de consultation | Prévoir des droits distincts pour administrer, opérer et consulter. Aucun portail public SC-Hub prévu pour le pilote. |
| Priorité | Collecte et stockage en premier | Reporter les dossiers d’événements, le rapprochement sémantique et les alertes de couverture à une version suivante. |
| Échelle | 100 sources enregistrées, 50 pages en moyenne par source et par passage | 5 000 pages pour un passage complet. Le nombre de tâches simultanées dépendra de mesures. |
| Fréquence | Variable selon la priorité et les limites autorisées | Chaque source a son calendrier. Les sources partageant un domaine respectent une limite commune. |
| Corpus initial | Actualités et communiqués institutionnels marocains | Titre, URL, dates, langue, source, résumé ou extrait autorisé et champs métier. Exclure le texte intégral. |
| Suivi technique | Dernier état par source et bilan de la campagne en cours uniquement | La clôture efface le bilan. Aucun historique de campagnes ni de tentatives. |
| Conservation | Données structurées actuelles uniquement | Une correction remplace la valeur courante. Aucune archive de pages HTML, de médias ou de versions métier. |
| Marché et langues | Maroc, français et arabe, puis anglais | Prévoir le texte arabe de droite à gauche, des filtres par langue et des essais bilingues. Ce choix concerne SC-Hub uniquement. |
| Rapprochement futur | Regroupement automatique des événements à forte confiance avec correction humaine | Prévoir des décisions explicables, des liens réversibles et une file de cas incertains. |

### Lecture croisée des deux conversations

La conversation **« Concevoir une architecture de scraping à grande échelle »** propose un moteur commun, des configurations par source et des opérations observables. On en retient la séparation entre le registre, les campagnes, l’exécution et les données. Les exemples à 300 ou 500 sites, les volumes illustratifs de résultats et la conservation intégrale des versions ne sont pas retenus pour le premier lancement.

La conversation **« Détection des articles similaires et regroupement des publications multi-sources »** propose d’analyser un fait à travers plusieurs publications. On en retient dès la V1 les identités stables, la langue, la provenance et la distinction des dates. Le dossier d’événement deviendra l’unité d’analyse de la version suivante. Il ne remplacera jamais les publications qui l’étayent.

Le reste de ce rapport distingue les faits vérifiés, les choix de conception recommandés et les simulations de charge. Il ne vaut ni autorisation de collecte réelle ni décision d’intégrer le CMS Africa-Chain.

**Repères** — [État actuel](#etat) · [V1](#v1) · [Charge](#charge) · [Architecture](#architecture) · [Événements](#evenements) · [Données](#donnees) · [Interface](#interface) · [Livraison](#livraison)

<a id="etat"></a>

## 2. Ce que les essais permettent d’affirmer

Les échanges décrivent une cible. Les résultats ci-dessous concernent le prototype SC-Hub-1 sur la machine de test. Le dossier local `Sc-hub/` accueille le cadrage de la future plateforme. Le projet web Africa-Chain est dans `Public/`.

| Constat vérifié | Ce qu’il permet de décider | Ce qui reste à prouver |
|---|---|---|
| Deux campagnes positives de suite sur deux sites synthétiques de trois pages. Lors de la dernière, huit appels Qwen terminés normalement en 7 min 25 s pour la campagne complète. | Reprendre le parcours de découverte comme point de départ pour qualifier une source. | Extraction régulière, pagination, flux externes, stabilité sur des centaines de sources. |
| Un essai antérieur a produit dix entrées distinctes, toutes associées à une seule URL de provenance. | Conserver le cas comme test de régression de l’extraction. | Parcours de plusieurs pages, écritures en base et actualisation incrémentale. |
| La première synthèse a atteint 4 096 tokens. Une autre a inventé des dates d’événements. La version retenue vérifie les choix structurés contre les observations. | Exiger une preuve locale pour chaque fait et prévoir l’état « incertain ». | Fiabilité de l’analyse éditoriale, des traductions et des regroupements intersources. |
| Le serveur de test disposait de 4 processeurs logiques, 6 827 Mio de RAM et 32 Gio disponibles sur sa partition racine. Un relevé a montré 171 Mio de RAM disponibles. Un autre a montré 2 459 Mio de swap utilisés. | Commencer avec une seule inférence à la fois et mesurer l’impact des traitements concurrents. | Débit soutenu, dimensionnement du stockage et marge en exploitation. |
| Un manifeste d’infrastructure déclare PostgreSQL, Redis et RustFS. | Vérifier ces services avant de choisir ceux à réutiliser. | Affectation à SC-Hub, versions, quotas, sauvegardes, restauration et accès applicatifs. |

**Le risque de capacité est mesurable.** Lors de la dernière campagne, 433,46 secondes sur environ 445 ont été consacrées aux appels du modèle, soit près de 97 %. À coût identique, répéter ce scénario de six pages pour 100 sites de trois pages prendrait environ 6 h 11 en série. C’est une illustration du coût de la découverte assistée. Elle ne mesure ni le débit de Scrapy seul ni le coût de l’extraction courante.

Le HTTP 400 historique n’a pas été reproduit. Le test injecté confirme la gestion de l’erreur. La cause initiale reste ouverte. Les tests en sites isolés ne lèvent pas les réserves de l’audit réseau antérieur.

**Preuves locales** — [Essais historiques](../Public/audit/02-infrastructure/derniers-tests-sc-hub.md), [campagnes et neuf scénarios](../Public/audit/05-sc-hub-validation/06-multisite-validation-report.md), [correctifs de l’agent](../Public/audit/05-sc-hub-validation/07-corrections-and-regressions.md), [bilan de validation](../Public/audit/05-sc-hub-validation/08-final-assessment.md) et [observations serveur](../Public/audit/evidence/infrastructure/observations.md).

<a id="v1"></a>

## 3. Périmètre de la première version

### Parcours de l’équipe interne

L’opérateur crée une source, associe un plan à sa structure et vérifie son périmètre. Il lance une campagne sur les sources éligibles ou laisse le planificateur le faire. Il suit séparément les réussites, les passages sans nouveauté, les passages incomplets, les refus et les erreurs. Il peut suspendre une source ou reprendre une tâche sans relancer toute la campagne.

Le lecteur interne consulte les objets courants par source, type, langue, date et état de fraîcheur. Il voit le lien d’origine, la dernière observation réussie et l’éventuel retard de mise à jour. Il doit pouvoir distinguer une source qui n’a rien publié d’une source que SC-Hub ne parvient plus à lire.

L’administrateur gère les accès, les règles communes aux domaines et les configurations autorisées. Ces responsabilités représentent des permissions proposées, pas forcément trois personnes distinctes.

### Données du pilote

Le pilote marocain couvre les **actualités et les communiqués institutionnels**. Les deux types partagent une fiche courante. Les extensions métier ci-dessous sont proposées pour éviter de refaire l’extraction lors du passage aux dossiers d’événements.

| Groupe | Champs | Règle proposée |
|---|---|---|
| Référence | Source, URL, titre, langue | Requis pour publier une fiche dans l’interface. Conserver l’écriture d’origine, notamment en arabe. |
| Dates | Publication, modification annoncée, observation | Distinguer les dates déclarées par l’éditeur de celles mesurées par SC-Hub. Laisser inconnue une date absente. |
| Aperçu | Résumé ou extrait autorisé | Facultatif. Omettre le champ si la source ne le permet pas. Exclure le corps intégral, y compris dans les champs libres. |
| Actualité | Rubrique, lieu, acteurs explicitement cités | N’enregistrer que les attributs permis et vérifiables. |
| Communiqué | Institution émettrice, référence, objet, montant et unité éventuels | Distinguer l’émetteur du site qui relaie le communiqué. Ne pas déduire que le site est l’auteur. |

Exemple fictif de fiche bilingue à tester en deux publications distinctes — « Annonce de l’extension du terminal Atlas » et « الإعلان عن توسعة محطة أطلس ». En V1, chaque publication reste consultable dans sa langue et renvoie à sa propre URL. Le rapprochement viendra ensuite.

### Ce que signifie « données structurées actuelles uniquement »

| Élément | Traitement |
|---|---|
| Objet métier courant | Conserver une seule représentation active par identité dans la source avec provenance, dates et champs autorisés. |
| Objet modifié | Remplacer la valeur précédente sans constituer une collection des versions antérieures. |
| Objet disparu d’une page | Marquer l’incertitude et recontrôler selon la politique de la source avant retrait. |
| HTML, PDF, images et captures | Aucune archive. Traiter temporairement le strict nécessaire. Ne pas copier les contenus bruts dans les journaux. |
| Données techniques | Garder le dernier état de chaque source et le bilan de la campagne ouverte uniquement. |
| Fichiers du prototype | Les fixtures, sauvegardes et preuves d’essais existantes restent distinctes de la base produit. Ce cadrage ne déclenche aucune suppression. |

**Cycle de vie recommandé.** Une seule campagne ouverte à la fois peut regrouper plusieurs sources. Pendant son exécution, son bilan contient les compteurs, le statut des tâches, le numéro de tentative courant, les clés de lots reçus et les motifs d’erreur expurgés nécessaires à la reprise. La fin des traitements ouvre une étape de vérification. L’opérateur peut relancer les échecs avant clôture. Pour les campagnes planifiées, prévoir une clôture automatique après une fenêtre de revue à convenir.

À la clôture ou à l’annulation, mettre à jour le dernier état par source, supprimer le bilan et ses détails, vider les messages associés et refuser tout retour tardif qui ne correspond à aucune campagne ouverte. Aucun rapport de campagne archivé, historique d’erreurs, export automatique ou copie des charges utiles dans les journaux. Une panne après clôture se diagnostique à partir de l’état courant ou par un nouveau test. On perd la comparaison entre campagnes et la reconstitution exacte d’un incident ancien.

Le maintien du seul état courant n’implique pas une durée de conservation illimitée. Définir pour chaque type les conditions de retrait, la durée d’inactivité acceptable et le traitement des objets expirés.

### Frontières de la V1

- **À livrer** — Pilotage privé, registre, plans configurables, cadence par source, réception des résultats, stockage, recherche, visibilité des anomalies et reprise.
- **À réserver pour la suite** — Dossiers d’événements, comparaison interlangue, détection des angles, analyse des divergences, alertes éditoriales et interrogation en langage naturel.
- **À garder séparé** — Le site Africa-Chain, ses utilisateurs et sa base. Le [contrat d’intégration envisagé](../Public/Documentations/documentations-actualisées/08-integrations/sc-hub-1/README.md) reste documentaire. L’équipe de SC-Hub travaille directement avec le serveur de traitement, sans publication automatique vers Wagtail.

<a id="charge"></a>

## 4. Dimensionnement du pilote

**Un passage sur les 100 sources représente en moyenne 5 000 pages.** Ce chiffre ne fixe ni un quota journalier ni une limite commune à tous les sites. Six pages de découverte assistée et six pages d’extraction à partir d’un plan validé ont des coûts différents.

### Volumes et fenêtres de traitement

Pour chaque source, multiplier ses pages moyennes par sa fréquence de passage puis additionner les résultats. Pour une fréquence hebdomadaire, diviser par sept pour calculer une moyenne quotidienne. Planifier séparément les pointes et les reprises.

| Scénario illustratif | Calcul | Pages |
|---|---|---:|
| Un passage complet | 100 × 50 | 5 000 par passage |
| Toutes les sources une fois par jour | 100 × 50 × 1 | 5 000 par jour |
| Cadence mixte, 20 prioritaires quatre fois par jour, 50 quotidiennes, 30 hebdomadaires | 20 × 50 × 4 + 50 × 50 + 30 × 50 ÷ 7 | ≈ 6 714 par jour en moyenne |
| Même cadence, toutes les hebdomadaires le même jour | 4 000 + 2 500 + 1 500 | 8 000 ce jour-là |
| Doublement de la profondeur moyenne sur les 100 sources | 100 × 100 | 10 000 par passage |

À 5 000 pages sur huit heures, le débit global utile à tenir est de **625 pages par heure**, soit environ 10,4 par minute. Sur deux heures, il atteint 41,7 par minute. Ces fenêtres sont des simulations. Les requêtes de contrôle, reprises, redirections et appels de pagination supplémentaires sont à ajouter. Une page peut produire zéro, un ou plusieurs éléments.

La cadence mixte représente environ 201 429 pages sur 30 jours en moyenne. Elle n’implique pas 201 429 lignes de données supplémentaires. Un élément inchangé ne crée aucune nouvelle copie métier. À l’inverse, 100 sources qui publient continuellement de nouveaux objets peuvent faire croître la base même sans conserver de versions.

### Capacité et stockage

Le dimensionnement du stockage doit partir des **objets distincts encore conservés**. À titre d’exercice, 100 000 objets courants de 5 Kio représentent environ 488 Mio de données utiles. Avec 20 Kio par objet, le même catalogue représente environ 1,91 Gio. Ajouter ensuite les index, l’espace de maintenance, le suivi technique et les sauvegardes mesurés. Ces hypothèses ne constituent pas un engagement de capacité.

Le pilote doit mesurer, par type de source, les pages utiles par minute, le nombre d’objets distincts par page, la taille médiane et haute des objets, la durée de traitement, les erreurs et les pointes de mémoire. Une limite de 50 pages trop basse pour une source active peut laisser des nouveautés hors du passage. Le rapport doit alors indiquer « passage limité » et conserver un point de reprise.

### Politique d’exécution recommandée au départ

- Démarrer avec un processus de collecte HTML et une tâche active par domaine. Appliquer la limite la plus restrictive entre configuration, conditions de la source et capacité disponible. Répartir les échéances pour éviter un départ simultané.
- Réserver Qwen à la qualification d’une source, aux changements de structure et aux diagnostics ciblés. Aucune obligation de le solliciter pour chaque page courante. Garder une seule inférence active sur le serveur actuel.
- Comparer les essais à froid et à chaud. Laisser le modèle expirer lorsqu’il n’est plus demandé. Vérifier la mémoire disponible et l’activité du swap avant d’augmenter le nombre de tâches simultanées.
- Mesurer avec 2, 10, 25, 50 puis 100 sources de test, y compris des sources partageant un domaine. Augmenter la concurrence uniquement si les files prennent du retard et que les limites de domaine et de mémoire le permettent.
- Garder 300 à 500 sources comme scénario d’évolution issu de la première conversation. Les 30 tâches simultanées illustrées dans cet échange ne sont ni un réglage retenu ni une capacité prouvée.

<a id="architecture"></a>

## 5. Architecture et fonctionnement d’une campagne

### Répartition des responsabilités

| Composant proposé | Responsabilité | Limite à respecter |
|---|---|---|
| Interface privée et API SC-Hub | Administrer les sources, piloter la campagne ouverte et examiner les fiches courantes. | Ne pas exposer les outils d’administration de la machine dans l’interface. |
| Orchestrateur Python | Sélectionner les sources éligibles, figer les configurations, créer les tâches, réguler le débit et clôturer les campagnes. | Une panne de site ne bloque pas les autres. |
| Redis et Celery | Distribuer et coordonner les tâches asynchrones. | L’état durable reste dans PostgreSQL. |
| Scrapy et connecteurs API | Appliquer un plan validé ou interroger une API autorisée. | Réserver le navigateur automatisé aux sources dont le besoin est démontré. |
| Traitement des données | Contrôler le schéma, normaliser, identifier les changements et conserver la provenance. | Une donnée rejetée doit rester explicable et ne doit pas remplacer une donnée validée. |
| Analyse documentaire, version suivante | Rechercher les rapprochements, organiser les événements et proposer des analyses sourcées. | La collecte courante doit pouvoir continuer quand le modèle est indisponible. |
| PostgreSQL | Stocker les fiches courantes, les configurations actives et le suivi autorisé. | RustFS est sans usage prévu en V1 en l’absence d’archives brutes. |

**Choix technique recommandé.** Commencer avec une application Python modulaire, une API et des processus de traitement séparés. Django et DRF constituent une option cohérente si l’administration des sources et la revue sont prioritaires. FastAPI reste une alternative si le premier livrable se limite à l’ingestion. Garder un seul cadre applicatif pour le démarrage, un projet Compose propre à SC-Hub et une base distincte de celle du CMS. Aucun besoin de déployer d’emblée chaque module sur une machine différente.

### Contrat entre plateforme et serveur

Une connexion directe au serveur s’exprime par une API métier authentifiée. SC-Hub-1 conserve son rôle d’exécutant. La plateforme tient le registre et rapproche les résultats de chaque tâche. Le travail de l’agent actuel reste exploitable au moyen d’un adaptateur qui lit les fichiers de campagne. La première recette peut ainsi être menée avec les résultats historiques et synthétiques, sans contacter de nouveau site.

| Échange proposé | Informations minimales | Comportement en cas de reprise |
|---|---|---|
| Tâche disponible | Référence de tâche, source, type d’opération, configuration validée, limites et échéance | Une prise en charge expirée peut être réattribuée. Seule la tentative active peut livrer des résultats. |
| Avancement | Tâche, tentative, étape, horodatage et compteurs | Une mise à jour ancienne ne doit pas faire régresser l’état final. |
| Lot de résultats | Version du format, références de tâche et de page, date d’observation, éléments structurés autorisés et identifiant de lot | Même lot et même contenu donnent le même accusé. Un contenu différent avec la même clé exige une revue. |
| Fin de tâche | État, quantités acceptées et rejetées, cause d’échec éventuelle | Clôture après rapprochement des lots attendus. Une page absente et une page sans nouveauté sont deux issues distinctes. |

La découverte actuelle produit des observations de structure et des synthèses. Le futur contrat d’extraction devra apporter les publications elles-mêmes. Importer un fichier `analysis.txt` comme un article créerait une fausse provenance.

### Du registre au bilan

1. **Qualifier la source.** Identifier l’éditeur, les domaines, les langues, les usages autorisés, la fréquence, les limites et la conservation. Une source enregistrée peut rester inactive.
2. **Tester le plan.** Prioriser une API ou un flux documenté lorsqu’il convient. Sinon, tester l’extraction HTML sur un échantillon. Prévoir un navigateur rendu uniquement si nécessaire. Valider le schéma, les sélecteurs et la pagination. Garder le plan actif et le résultat du dernier test.
3. **Planifier.** Créer une tâche par source et opération à l’échéance. Verrouiller le plan actif pendant le traitement de la source. Appliquer des contraintes communes par domaine, y compris entre campagnes.
4. **Exécuter.** Séparer logiquement découverte, collecte HTML/API, validation et enregistrement. Isoler les tâches lourdes. En cas de refus d’accès ou de défi interactif, suspendre pour revue. Face à une limitation de débit, respecter le délai indiqué. Réserver les reprises bornées aux erreurs transitoires.
5. **Valider.** Contrôler le type des données, les champs indispensables, la langue et les dates. Écarter les entrées invalides et compter les rejets par motif sans stocker leur contenu. Si la structure change ou que le rendement s’effondre, réexaminer le plan avant de reprendre.
6. **Enregistrer.** Mettre à jour chaque fiche valide et ses dates d’observation dans une transaction. Réutiliser le plan courant pour les passages suivants.
7. **Vérifier puis clôturer.** Présenter les sources prévues, traitées, suspendues et en échec ainsi que les pages visitées, objets acceptés, nouveaux, modifiés, inchangés et rejetés. Effacer le bilan à la clôture selon la règle de la section 3. Ne jamais interpréter automatiquement une absence lors d’un passage comme une suppression.

<a id="evenements"></a>

## 6. Comment passer des publications à un dossier d’événement

**Version suivante.** L’unité de travail de la V1 est la source et son dernier résultat. Quand la plateforme saura fournir ces données de façon fiable, l’analyste pourra examiner les événements qui relient plusieurs publications. Les règles suivantes sont proposées pour cette extension.

### Un exemple de décision de bout en bout

Cas fictif conçu pour tester le raisonnement. Les noms et chiffres ne décrivent aucun projet réel.

| Publication | Ce que la source rapporte | Traitement attendu |
|---|---|---|
| A | Un opérateur annonce une extension du terminal Atlas pour 500 millions de dirhams. | Créer une publication et proposer un dossier pour l’annonce. |
| B | Un second site reproduit exactement le communiqué A. | Garder B et sa provenance. Sur le jeu synthétique, identifier la copie. Sur données réelles, exiger un indice de reprise. Aucun apport indépendant établi. |
| C | Un média décrit la même annonce sous un angle social, avec un montant de 600 millions. | Relier au dossier si les indices concordent. Vérifier unité, périmètre et date avant de signaler un désaccord. |
| C, seconde version | Le média rectifie le montant à 500 millions. | Remplacer la valeur courante et réévaluer le désaccord. Invalider les synthèses qui dépendent du chiffre précédent. |
| D | Une publication en arabe traite de la même annonce, sans montant. | Examiner le rapprochement interlangue. L’absence d’un montant ne contredit aucune valeur. |
| E | Quelques mois plus tard, un média annonce l’inauguration de cette extension. | Créer un autre événement, relié au même projet et au même sujet. |

Pour l’annonce, l’écran affiche **4 publications, 4 sites éditeurs et 3 textes distincts** sur un corpus de test contenant les textes intégraux si A et B sont les seules copies et si A à D viennent de quatre sites. La correction de C ne crée pas une cinquième publication. Le nombre de confirmations indépendantes reste inconnu. Une copie intégrale ne prouve pas à elle seule quel site a publié l’original.

**Limite du corpus réel.** Avec les seules fiches retenues, afficher quatre publications et, si leurs identités sont vérifiées, quatre éditeurs. Afficher « nombre de textes distincts inconnu ». Deux extraits identiques peuvent provenir de textes différents. Une attribution explicite permet de signaler une reprise déclarée. Les rapprochements automatiques restent possibles quand les faits structurés suffisent. Si le montant de C manque dans les champs autorisés, le système ne peut pas signaler la divergence.

### Règles de rapprochement proposées

| Question | Indices utiles | Décision |
|---|---|---|
| Est-ce la même publication dans la même source ? | Identifiant source stable, URL canonique, redirections reconnues, alias actuels | Mettre à jour l’observation. En cas de réutilisation d’URL pour une autre histoire, demander une revue d’identité. |
| Le texte a-t-il déjà été diffusé ailleurs ? | Attribution explicite ou proximité des extraits. Comparaison intégrale réservée au jeu synthétique | Réserver `exact_duplicate` à une égalité démontrée. Sinon proposer `near_duplicate` pour revue si les indices le justifient. Conserver chaque publication. |
| Les textes décrivent-ils la même occurrence ? | Action, objet, acteurs, lieu, date des faits et contexte | Proposer `same_event`. Une date de publication proche ou un titre similaire ne suffisent pas. |
| Ont-ils seulement une thématique commune ? | Secteur, projet, mots-clés, entités communes | Classer `same_topic` ou `related`. Ne pas augmenter le nombre de médias couvrant l’événement. |
| Les indices sont-ils insuffisants ou contradictoires ? | Dates ambiguës, homonymes, conflit d’actions, contexte manquant | Conserver le candidat avec justification et statut à examiner. Pouvoir le rejeter. |

Le type de lien et la provenance éditoriale répondent à deux questions différentes. Une publication peut couvrir le même événement et être une reprise. Distinguer les rôles « origine présumée », « syndication », « réécriture », « couverture indépendante présumée » et « inconnu ». Conserver les indices et le niveau de confiance. Le premier contenu observé par SC-Hub n’est pas nécessairement le premier publié.

### Moteur de sélection

1. Normaliser prudemment l’URL, la langue et les dates. Garder l’URL originale et distinguer publication, découverte, correction et date des faits.
2. Chercher d’abord les identités connues et les reprises attribuées. L’empreinte des champs courants détecte une modification de fiche. Elle ne prouve aucune copie intégrale entre médias.
3. Construire une liste courte de candidats à partir des entités, de l’action, des dates et de la recherche textuelle. Comparer aussi les dossiers existants. Éviter de rattacher automatiquement C à A uniquement parce que B ressemble aux deux.
4. Évaluer ensuite la recherche vectorielle multilingue sur des exemples annotés. Un modèle d’embeddings sert à retrouver des candidats. Qwen intervient sur les dossiers retenus ou les ambiguïtés qui le justifient.
5. Enregistrer les indices favorables et défavorables, la version des règles et la décision. Réexaminer les liens affectés par une correction, une scission ou un retrait.

### Automatisation et correction humaine

Le porteur retient le regroupement automatique à forte confiance. Pour l’activer, commencer en observation sur un corpus annoté. La règle proposée exige une action et un objet compatibles, des acteurs ou un lieu concordants, une chronologie plausible et l’absence de conflit décisif sur l’identité du fait. Un désaccord sur un montant peut justifier une alerte à l’intérieur du dossier. Une action différente, par exemple une inauguration après une annonce, justifie deux événements liés.

Une confiance intermédiaire alimente la file de revue. Une confiance faible laisse les articles séparés. Une décision humaine corrigeable prime sur le recalcul automatique pour les mêmes entrées. Après une scission ou une fusion, recalculer les compteurs, réévaluer les alertes et empêcher qu’une décision rejetée soit réappliquée silencieusement.

Le chiffre de 89 % de la deuxième conversation n’est pas un seuil de décision. Calibrer les seuils par type de relation et par paire de langues, en contrôlant séparément les événements fusionnés à tort et les couvertures réellement liées qui échappent au regroupement.

<a id="donnees"></a>

## 7. Proposition de modèle PostgreSQL

**Principe V1.** Une ligne métier par élément courant dans sa source. Les identifiants, URL, langues, dates et états utilisés dans les recherches ont des colonnes explicites. Les champs spécifiques à un type d’objet peuvent être conservés en JSONB après validation. Le schéma ci-dessous est une proposition logique pour guider la conception. Aucune migration n’est fournie ni exécutée.

### Tables de la V1

| Table ou ensemble | Champs et règles utiles |
|---|---|
| `sources` | Identifiant, nom, type, URL de base, éditeur déclaré, langues et périmètre autorisé, état, référence au plan actif. Le pilote marocain n’impose pas de figer un pays dans le code. |
| `domains`, `source_domains` | Hôte ou groupe de cadence, délai, concurrence autorisée et suspension. Une source peut utiliser plusieurs domaines, plusieurs sources partager le même domaine. Unicité du couple. |
| `source_configs`, `extraction_schemas` | Stratégie, points d’entrée, sélecteurs, pagination, schéma attendu, limites, dernier test et validation. Ne pas inclure de vrais contenus collectés dans les exemples de configuration. |
| `source_schedules`, `source_health` | Fuseau, priorité, cadence, prochaine échéance, dernier succès, point de reprise, erreurs consécutives et motif de suspension. |
| `campaigns`, `crawl_jobs` | Données temporaires de la seule campagne ouverte, avec compteurs et clés de lots. Chaque tâche référence sa source, l’opération et le plan retenu. Clé d’idempotence unique pour éviter les doubles lancements. |
| `collected_items` | Source, type, identité stable, URL originale et canonique, langue, champs autorisés, données spécifiques, empreinte courante, première et dernière observations, dernière modification détectée sans référence persistante à une tâche. Contrainte unique sur la source, le type et l’identité stable. |
| `item_aliases` | Identifiants ou URL équivalents nécessaires pour retrouver l’objet courant après un changement d’adresse validé. Aucune copie des contenus précédents. |

### Règles d’écriture

1. Utiliser l’identifiant stable fourni par la source lorsqu’il est fiable. À défaut, établir l’identité dans la source à partir de l’URL canonique. Un titre seul ne constitue pas une identité.
2. Calculer l’empreinte sur les champs métier autorisés et normalisés. Exclure l’heure de passage et les marqueurs volatils. L’empreinte décrit ce qui est réellement enregistré.
3. Sur une première observation, insérer l’objet. Si l’empreinte est identique, actualiser la dernière observation. Si elle change, remplacer les champs courants et leur empreinte dans une transaction. Ne pas insérer de ligne d’historique.
4. Si le traitement est rejoué après une panne, reconnaître le lot, ne compter qu’une seule fois son résultat et empêcher une ancienne observation d’écraser la plus récente. En cas d’identité ambiguë, bloquer la mise à jour et demander une revue.
5. Si l’extraction est invalide, garder le dernier objet valide, indiquer son ancienneté et signaler le défaut. Un passage vide ne justifie pas une suppression automatique. Une demande de retrait ou une expiration déclenche un traitement distinct qui couvre aussi les caches et exports concernés.

**Index prioritaires.** Prochaine échéance des sources actives, tâches par état et priorité, identité unique, dernière observation, langue et date de publication. Ajouter des index sur les champs JSONB ou sur des vecteurs seulement si les recherches mesurées le justifient.

**Conséquence assumée.** Pendant la campagne, la V1 peut dire qu’une fiche a changé et montrer son état actuel. Elle ne peut pas restituer un montant remplacé ni démontrer mot pour mot ce qu’un média affichait hier. Une sauvegarde de reprise ne doit pas servir d’archive éditoriale. Exclure le suivi temporaire des sauvegardes applicatives. Définir la politique de reprise avant le pilote et vérifier les retraits avant toute remise en service.

### Extension pour les événements, version suivante

Les tables ci-dessous sont différées. Les liens vers un article ou une assertion doivent indiquer l’empreinte courante qui a servi au calcul. Si elle est remplacée, invalider les résultats concernés et les recalculer. Ne pas reconstruire discrètement un historique des textes à travers les synthèses ou les vecteurs.

| Relations proposées | Fonction |
|---|---|
| `articles`, `publishers`, `source_publishers` | Extension spécialisée en relation un à un avec un élément courant de type article. Les rubriques et domaines d’un même éditeur ne multiplient pas le nombre de médias. |
| `entities`, `entity_aliases`, `article_entities` | Entités normalisées, variantes multilingues, mentions, rôles et incertitudes. Autoriser plusieurs entités homonymes. |
| `article_matches` | Paire ordonnée d’articles distincts, relation, indices favorables ou défavorables, méthode, confiance, statut et motif de correction. Éviter les calculs en double dans les deux sens. |
| `event_clusters`, `event_articles` | Action, objet, lieu, période et état du dossier. Relation plusieurs-à-plusieurs pour un article couvrant plusieurs faits. Rôle de la publication et confiance pour chaque rattachement. |
| `topics`, `event_topics` | Des événements distincts peuvent contribuer au même thème ou projet sans être fusionnés. |
| `claims`, `claim_evidence` | Assertion, valeur, unité, date, périmètre et renvoi au champ ou à l’extrait autorisé dans l’état courant. Signaler les divergences sans trancher par majorité. |
| `analyses`, `analysis_inputs` | État de validité, méthode, sources effectivement utilisées et liens vers les dossiers. Suspendre une conclusion dont les preuves ne sont plus disponibles. |
| `notification_rules`, `notifications`, `review_decisions` | Règle, destinataire, déclenchement unique, correction humaine, motif et effet sur les dossiers. Conserver la décision sans recopier de texte retiré. |

Une recherche vectorielle avec pgvector reste une option à comparer à la recherche lexicale. Si elle est adoptée, identifier le modèle et la méthode de préparation, puis renouveler ou supprimer les représentations en même temps que les contenus concernés.

<a id="interface"></a>

## 8. Exploitation par les utilisateurs

Les quatre premiers écrans constituent la V1. Les trois derniers et les règles éditoriales qui suivent appartiennent à la version suivante.

### Écrans et décisions

| Écran | Question à laquelle il répond | Action principale |
|---|---|---|
| Tableau de bord | Quelles sources sont à jour ou en difficulté ? | Ouvrir les erreurs bloquantes, les nouveautés et les sources à revoir. |
| Fiche source | Qui publie, que puis-je traiter et avec quel plan ? | Examiner la dernière collecte, tester une version, la valider ou suspendre la source. |
| Campagne | Quel travail reste en attente et pourquoi ? | Isoler un échec, lire le motif courant et reprendre uniquement la partie affectée. |
| Publication | Où cette information a-t-elle été observée et quand a-t-elle été actualisée ? | Consulter la valeur actuelle, sa source et la date de dernière modification détectée. |
| File de rapprochement | Pourquoi ces publications sont-elles rapprochées ? | Confirmer, corriger ou rejeter avec un motif. |
| Dossier d’événement | Quels faits sont communs, divergents ou seulement supposés ? | Examiner la chronologie, les passages associés et les angles de couverture. Détacher un article, fusionner ou scinder un dossier. |
| Suivi thématique | Quels événements distincts contribuent à une tendance ? | Filtrer par période, entité, langue et source, puis produire un rapport sourcé. |

### Alertes proposées pour le futur pilote événementiel

Les seuils ci-dessous sont des **hypothèses de test configurables** inspirées du deuxième échange. Le nombre d’éditeurs est calculé après résolution des alias. Un éditeur inconnu n’augmente pas artificiellement le nombre de médias distincts.

| Déclencheur d’essai | Message ou traitement | Précaution |
|---|---|---|
| Reprise explicitement attribuée sur 2 sites | Reprise détectée | Notification de diffusion, sans prétendre à une double confirmation. |
| 3 éditeurs dans un même dossier | Couverture multisource | Indiquer les reprises connues, les incertitudes et les liens vers les pièces. |
| 5 éditeurs supplémentaires depuis le dernier signalement | Couverture en progression | Un envoi par franchissement, avec le delta et la période. |
| Deux valeurs incompatibles pour la même assertion | Divergence à examiner | Vérifier la comparabilité et soumettre à un analyste. Ne jamais retenir la majorité comme preuve. |
| Changement de structure ou échecs répétés | Source à revoir | Alerte technique à l’opérateur, distincte des alertes éditoriales. |

Avant cette extension, valider la conservation des décisions éditoriales et du dernier seuil signalé par dossier. Commencer par une boîte interne et un récapitulatif périodique. Distinguer l’événement, la règle et son franchissement pour éviter une nouvelle alerte à chaque passage. Si un dossier est scindé ou une information rectifiée, recalculer les indicateurs, signaler les conclusions obsolètes et appliquer la correction humaine en vigueur. Reporter les canaux externes jusqu’à validation des destinataires et usages.

### Ce que doit contenir une analyse

Une synthèse utile présente la période, le périmètre des sources, les événements, les acteurs, les points communs, les désaccords et les zones sans preuve. Chaque assertion importante renvoie à la publication et à un emplacement encore vérifiable. Si la source change et que la preuve disparaît, indiquer que l’assertion n’est plus vérifiable. La chronologie distingue première publication connue et première détection par SC-Hub. L’analyse de propagation doit séparer l’ordre d’apparition d’un lien de reprise démontré.

Les angles éditoriaux peuvent être comparés sur un même dossier, par exemple emploi, investissement et environnement. Une différence d’angle ne constitue pas une divergence factuelle. L’analyse transversale réunit ensuite plusieurs dossiers par thème ou entité, avec une indication des sources indisponibles. Un volume de couverture élevé ne suffit pas à conclure à l’importance réelle d’un événement.

<a id="livraison"></a>

## 9. Feuille de route et critères de passage

### V1 — Collecte et état courant

| Lot | Livrable | Preuve attendue pour passer à la suite |
|---|---|---|
| 1. Réception | Interface privée minimale, rôles, contrat de résultats et import d’une campagne de test | Rejouer deux fois le même lot sans doublon. Identifier le serveur, la tâche et la source. Afficher distinctement une découverte et une extraction. |
| 2. Registre | Sources, domaines, plans validés, calendriers et état de santé | Une nouvelle source compatible est ajoutée par configuration. Une source suspendue reste visible mais ne reçoit plus de tâche. |
| 3. Stockage | Schémas de données courantes, validation, normalisation et recherche | Premier passage, passage identique, correction puis défaut d’extraction. Un seul objet courant, dernière valeur valide préservée et erreur visible. |
| 4. Pilotage | Déclenchement, planification, file de tâches, reprise ciblée et annulation | Un travailleur interrompu ne provoque pas de doubles écritures. Deux sources sur le même domaine respectent ensemble la limite fixée. |
| 5. Recette | Tableau de bord bilingue, diagnostics, restauration isolée et essais de charge | Montrer les résultats aux cinq paliers de charge. Reconstituer les totaux depuis les tâches. Démontrer une restauration puis une reprise sans doublon. |
| 6. Pilote | Activation contrôlée de sources validées | Liste approuvée, périmètre de données défini, conditions d’accès documentées, budgets de passage mesurés et décision explicite de l’équipe. |

### Jeu de recette minimum

| Cas | Attendu |
|---|---|
| Même contenu revu trois fois, puis corrigé | Un objet courant, aucune ancienne valeur consultable et une seule modification détectée lors du changement. |
| Deux sources publient le même texte | Deux identités de publication en V1. Le futur rapprochement pourra les relier sans les fusionner. |
| Contenu français et arabe, dates et chiffres écrits différemment | Affichage lisible dans les deux sens, langue conservée, date ambiguë signalée, aucune traduction inventée. |
| Réponse vide, changement HTML ou erreur de pagination | Diagnostic distinct, reprise possible et aucune suppression de masse. |
| Un lot redélivré après une interruption | Aucun double comptage ni écrasement d’une observation plus récente. |
| Refus d’accès, limite de débit ou source suspendue | Respect de la suspension ou du délai avant reprise, sans tentative de contournement. |
| Clôture, puis retour tardif d’un lot | Aucun bilan ni détail de tâche récupérable. Lot refusé. Dernier état de la source et fiches valides toujours disponibles. |
| Page contenant le texte intégral et un extrait autorisé | Seul l’extrait autorisé figure dans la fiche. Aucun corps intégral dans la base, les files de résultats ou les journaux. |
| Modèle indisponible | Les collectes disposant d’un plan valide continuent. La qualification assistée peut être relancée ultérieurement. |
| Tentative de lecture par un profil non autorisé | Accès refusé sans divulgation de contenu. |

### Version suivante — Dossiers et analyse

Commencer par un corpus marocain annoté en français et en arabe. Inclure reprises intégrales, textes partiels, traductions du même fait, homonymes, annonces successives, rectifications et divergences de montants. Tester les mêmes cas dans les deux directions linguistiques. Ajouter l’anglais après cette recette.

Comparer la recherche textuelle et factuelle à l’apport d’un modèle multilingue. Mesurer la précision des regroupements automatiques, le rappel des liens attendus, le nombre de dossiers à corriger, le temps de revue et la part des alertes utiles. Fixer les seuils acceptables avec les analystes avant l’activation automatique. Toute modification du modèle doit pouvoir être comparée aux décisions de référence.

### Conditions proposées pour ouvrir le pilote

À chaque palier, avant clôture, vérifier que toutes les tâches prévues ont une issue explicite, que les compteurs concordent et que les scénarios de reprise ne créent aucun doublon. Bloquer le passage au palier suivant si une donnée interdite persiste, si une ancienne observation remplace une donnée récente ou si une limite par domaine est dépassée. Les seuils de temps de traitement et de mémoire restent à fixer sur les essais de charge. Les mesures de diagnostic de la V1 se consultent en direct ou dans le bilan ouvert.

### Pilotage et décisions de lancement

- **Produit** — Sélectionner les premières sources, les champs autorisés par type, les priorités et la fenêtre de fraîcheur utile.
- **Exploitation** — Mesurer le débit et la profondeur des files, suivre les délais, refus, échecs, volumes, mémoire et swap. Tester la reprise et convenir d’objectifs de restauration.
- **Équipe de données** — Mesurer le taux de champs obligatoires renseignés, de rejets, de doublons techniques, de modifications et de sources dont le plan doit être revu.
- **Analystes** — Définir ensuite les cas de référence, les motifs de correction et les règles d’alerte. Ne pas confondre l’intérêt éditorial d’une information avec son volume de diffusion.

**Premier incrément conseillé.** Depuis l’interface privée, enregistrer deux sources fictives, charger une découverte existante, exécuter une extraction contrôlée, afficher les objets validés puis rejouer avec une modification et une panne. Cette démonstration doit rendre visibles l’état courant, la provenance, le bilan et la reprise. Elle établit le fonctionnement essentiel de SC-Hub avant de viser les 100 sources.
