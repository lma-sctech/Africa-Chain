# SC-Hub — Plan de construction du pilote connecté

**30 décembre 2026 · Plan de développement · Aucune installation réalisée par ce document**

## 1. Résultat attendu et décisions

Le premier jalon connecté est réussi quand l’administrateur choisit deux sources de test dans Next.js, clique sur **Lancer**, voit Ubuntu exécuter la découverte puis l’extraction et retrouve dans Django les publications attendues avec leur provenance. Le test doit réussir de nouveau après une coupure du tunnel sans doublon. La programmation arrive après cette preuve.

| Décision confirmée | Application au pilote |
|---|---|
| Poste de développement | Django, Next.js, PostgreSQL, planificateur et client SSH. Interface en français, contenu français et arabe avec sens de lecture adapté. Accès privé local, un seul compte administrateur nominatif au départ. |
| Serveur Ubuntu | Garder SC-Hub-1, Scrapy et Ollama sur la machine de test. Relier la plateforme au moteur par tunnel SSH privé. |
| Autonomie | Découverte puis extraction automatiques sur les sources préautorisées. Réutiliser le plan valide à chaque passage normal. |
| Programmation | Campagnes ponctuelles ou récurrentes, par source ou groupe, à l’heure du Maroc. Lancement manuel prioritaire dans l’ordre de développement. |
| Produit | Actualités et communiqués marocains en français et en arabe, anglais ensuite. 100 sources enregistrées, 50 pages en moyenne, cadence variable. |
| Conservation | Fiches structurées courantes, dernier état par source, bilan de la seule campagne ouverte. Aucun texte intégral ni historique technique de campagne. |

Le [cadrage produit](rapport-cadrage-sc-hub.md) reste la référence métier. Ce plan précise les choix ultérieurs. La validation humaine systématique d’un nouveau plan est remplacée, sur les sources préautorisées, par des contrôles automatiques et une revue des exceptions. Les comptes multiples, dossiers d’événements, rapprochements sémantiques et échanges avec Africa-Chain restent hors pilote. Les choix d’implémentation et seuils d’essai ci-dessous sont des recommandations.

## 2. Ce que l’audit change dans le plan

| Constat des 29 et 30 décembre 2026 | Décision de conception | À vérifier avant raccordement |
|---|---|---|
| [Réseau Ubuntu](../Public/audit/02-infrastructure/network-audit.md) et [contrôles de l’hôte](../Public/audit/02-infrastructure/security-audit.md) — seul SSH depuis le poste a été démontré. UFW filtre les entrées. | Garder une liaison privée et une identité de service dédiée. Aucune ouverture publique requise pour le pilote. | Vérifier l’identité de la machine, les flux réellement permis, les réseaux Docker, l’accès de l’équipe et le chemin de retour. |
| [SC-Hub-1](../Public/audit/02-infrastructure/sc-hub.md) — scripts Python, spiders, validateur de plans et fichiers JSON dans `~/sc-hub-1`. Le pipeline examiné renvoie l’élément. | Ajouter un adaptateur explicite pour transmettre les fiches à Django. Maintenir le moteur existant derrière cette interface. | Relever les entrées, sorties, droits, dépendances et modes d’arrêt réels de chaque script. Contrôler la pagination et les champs émis. |
| [Connectivité](../Public/audit/05-sc-hub-validation/01-connectivity-report.md) — le spider écrit une découverte, Python sur l’hôte contacte Ollama. | Respecter ce trajet. Seul l’exécutant Ubuntu orchestre Scrapy et l’analyse locale. | Vérifier le fonctionnement sans privilèges administratifs et l’expiration du modèle. |
| [Recette multisite](../Public/audit/05-sc-hub-validation/08-final-assessment.md) — deux succès sur deux sites fictifs de trois pages. Huit appels Qwen, 7 min 25 s sur le dernier passage. Le 400 historique reste inexpliqué. | Rejouer ce témoin avant toute évolution. Ajouter une preuve séparée d’extraction et d’écriture en base. | Tester aussi une page vide, une réponse tronquée, un 400 simulé et une panne du modèle. |
| [Ressources](../Public/audit/evidence/infrastructure/observations.md) — 4 processeurs logiques et 6 827 Mio de RAM. Minimum observé de 171 Mio disponibles lors des essais, puis récupération après expiration du modèle. | Une seule tâche lourde à la fois. Qwen intervient sur demande pour qualifier une structure. Les plans validés doivent fonctionner quand Ollama est arrêté. | Mesurer mémoire disponible, activité de swap, CPU, disque et durée à froid puis à chaud. Suspendre les admissions en cas de pression soutenue. |
| [Docker](../Public/audit/02-infrastructure/docker-audit.md) et [sauvegardes](../Public/audit/02-infrastructure/backup-recovery.md) — services déclarés, affectations et restauration à confirmer. | Créer une base et des identifiants dédiés. Réutiliser un service existant seulement après contrôle de l’isolation, des quotas et de la reprise. | Vérifier les volumes, tester une restauration isolée, documenter la perte admissible et le temps de reprise. |

**Limite de la preuve.** L’[audit historique](../Public/audit/02-infrastructure/derniers-tests-sc-hub.md) signale un écart de réseau du service de surveillance et des vérifications ignorées. Les essais synthétiques ultérieurs n’ont pas qualifié la sortie vers des sites tiers. Pour le premier site réel, faire valider le trajet réseau choisi, les usages permis, les limites de fréquence et les conditions d’arrêt. Laisser les circuits expérimentaux hors du pilote.

## 3. Organisation du code et choix techniques

Reprendre les conventions de [Django dans Public](../Public/backend/requirements.txt) et de [Next.js dans Public](../Public/frontend/package.json). Garder des dépendances, données, sessions, secrets et déploiements indépendants. Aucun accès aux tables Wagtail, aucun compte partagé et aucune publication vers Africa-Chain.

```text
Sc-hub/
  backend/        config, accounts, sources, campaigns, ingestion, publications, schedules
  frontend/       App Router, écrans privés, composants, client API généré
  runner/         adaptateur Python Ubuntu et tests du contrat avec SC-Hub-1
  contracts/      OpenAPI généré et exemples JSON synthétiques versionnés
  tests/          deux sites HTML isolés, tests bout en bout et de charge
  infra/          configurations de déploiement, supervision et procédures de reprise
  compose.yaml    projet Compose sc-hub, volumes et réseaux propres
  .env.example    noms de paramètres et valeurs factices
```

| Couche | Proposition et justification |
|---|---|
| Django + Django REST Framework | Monolithe modulaire. Django est responsable des permissions, transitions d’état, règles de collecte et transactions. Django Admin sert au support interne restreint. |
| PostgreSQL | Source de vérité. Contraintes uniques, transactions et verrous pour les actions concurrentes. Colonnes explicites pour les recherches, JSONB validé pour les attributs métier variables. |
| Next.js + TypeScript | App Router, rendu serveur des listes et fiches, composants interactifs pour lancement, progression et revue. Générer le client depuis drf-spectacular et OpenAPI. Éviter les caches partagés sur les données privées. |
| Exécution distante | Un processus Python supervisé sur Ubuntu consomme les tâches autorisées. Le travail long survit à la fermeture du navigateur. Django répond rapidement avec un identifiant. |
| Planification | Commencer par une commande Django dédiée exécutée périodiquement et une file de travail en base. Ajouter Celery et Redis si des traitements asynchrones supplémentaires ou les mesures de charge le justifient. Un seul mécanisme doit déclencher les échéances. |

**Dépendances.** Au démarrage, choisir des versions prises en charge et compatibles, verrouiller les dépendances Python et JavaScript et tester les mises à jour en intégration continue. Le projet Public fournit des conventions. Ses dépendances CMS ne sont pas nécessaires ici.

**Point de vigilance sur le dépôt.** Le workflow actif est dans [la racine Git](../.github/workflows/ci.yml). Ajouter un workflow dédié à SC-Hub avec répertoires de travail explicites. Utiliser des noms de projet Compose, ports locaux, réseaux et volumes distincts. Tester que les deux projets démarrent ensemble et qu’arrêter SC-Hub laisse Public intact.

## 4. Liaison privée entre le poste et Ubuntu

```text
Poste de développement                             Ubuntu
Navigateur → Next.js → /api/v1 → Django ↔ PostgreSQL
                                   ↑
Planificateur → services Django     │
                                   │
Entrée locale limitée à /runner/*  ← tunnel SSH ← Exécutant Python
                                                  ├─ Scrapy → pages autorisées
                                                  └─ Agent hôte → Ollama local
```

**Sens de la liaison.** Le poste établit la session SSH vers Ubuntu. Une redirection distante liée uniquement à la boucle locale d’Ubuntu permet à l’exécutant sur l’hôte d’appeler une entrée HTTP du poste dédiée aux routes de l’exécutant. Cette entrée filtre les chemins et méthodes avant Django. L’exécutant demande du travail et renvoie progression et résultats sur cette même liaison. Aucun accès à l’interface, à l’administration Django ou à PostgreSQL par ce tunnel.

1. Vérifier la clé d’hôte et les autorisations effectives de redirection. Réserver un compte et une clé au tunnel, restreindre l’écoute à l’adresse et au port prévus, désactiver les fonctions inutiles, dont shell interactif et transfert d’agent. Échouer explicitement si la redirection ne peut pas être créée. Vérifier depuis le réseau local que le point d’entrée reste inaccessible.
2. Superviser le tunnel sur le poste, avec détection des ruptures et reconnexion progressive. Le tableau de bord déclare la liaison opérationnelle uniquement après un échange authentifié avec l’exécutant. Vérifier aussi la compatibilité de version du contrat.
3. Lancer l’exécutant comme service non privilégié sur Ubuntu. Authentifier ses appels par un secret de service révocable, distinct de la session humaine, limité aux tâches assignées. Aucune clé SSH dans le navigateur ou les images. Renouveler le mot de passe de test précédemment communiqué avant le raccordement.
4. Tester comment invoquer le moteur sans accès général au démon Docker. Préférer un consommateur préinstallé dans l’environnement Scrapy, avec échange de fichiers JSON bornés dans un répertoire dédié et renommage atomique. Le service hôte pilote les étapes et contacte Ollama. Interdire les commandes libres, chemins fournis par le navigateur, accès sudo et montage du socket Docker. Si ce découplage est impossible, traiter ce point avant le premier lancement distant.
5. Installer l’adaptateur à côté du prototype. Relever la version de référence et sauvegarder les configurations avant modification. Utiliser un espace temporaire propre à chaque tâche ou tentative. Tester le nettoyage au succès, à l’arrêt et au redémarrage. Préserver les anciens essais séparément.

### Quand l’extraction peut suivre automatiquement la découverte

Une autorisation explicite par source couvre les hôtes, chemins, types de contenu, champs permis, taille des réponses, fréquence, profondeur et nombre de pages. Une source simplement enregistrée reste inactive. Pour un premier passage, faire découvrir un échantillon borné à Scrapy, soumettre les observations utiles à Qwen puis valider la proposition par des règles déterministes. Le modèle ne peut étendre aucune autorisation.

- Contrôler les URL au départ et à chaque redirection, la résolution réseau et les destinations effectivement accessibles. Interdire les services internes, locaux et de métadonnées depuis le collecteur réel. Isoler les sites fictifs dans un profil de test distinct. Appliquer les restrictions de la source, les délais demandés et un budget commun par domaine.
- Tester les sélecteurs et la pagination sur l’échantillon. Exiger des champs obligatoires valides, une identité stable, aucune boucle et aucun débordement de périmètre. En cas de succès, activer le plan et extraire automatiquement. Ensuite, réutiliser ce plan tant qu’il passe les contrôles.
- En cas de dérive, autoriser une seule requalification bornée si le périmètre reste inchangé. Si le doute persiste, si une réponse est tronquée ou si l’accès est refusé, suspendre la source concernée et afficher le motif. Les autres sources continuent. Pour une limitation temporaire, attendre le délai applicable avant une reprise bornée.
- Le fichier de découverte décrit une structure. La synthèse Qwen ne constitue jamais une publication. Seul un lot d’extraction conforme alimente les fiches.

## 5. Contrat de campagne manuelle

### Parcours de l’opérateur

1. **Sources.** Renseigner éditeur, adresse de départ, domaines permis, langue, profil de collecte, usage des extraits, limites, fuseau et priorité. Une source non qualifiée reste inactive. Plusieurs sources peuvent partager un domaine et son budget de requêtes.
2. **Préparation.** Choisir une ou plusieurs sources, ou un groupe. Afficher les exclusions et leur motif, l’état du serveur, les plans utilisés, le budget de pages et les règles d’arrêt. Les 50 pages de moyenne servent au dimensionnement. Le budget effectif dépend de chaque source.
3. **Lancement.** Confirmer une seule fois. Django revérifie les droits et l’éligibilité dans la transaction, fige le périmètre et crée les tâches. Deux clics avec la même clé renvoient la même campagne. Un autre lancement incompatible donne un conflit explicite.
4. **Suivi.** Afficher les sources en attente, en cours, réussies, sans nouveauté, limitées, suspendues et en erreur. Actualiser par requêtes espacées tant que la page est visible. Distinguer l’indisponibilité du serveur d’une collecte vide. Permettre de demander un arrêt propre ou de reprendre uniquement les échecs.
5. **Consultation.** Filtrer les fiches par source, type, langue, date et fraîcheur. Distinguer date de publication, date des faits si connue et date de collecte. Afficher les titres arabes de droite à gauche, le lien d’origine et les restrictions éventuelles.
6. **Clôture.** Réconcilier les compteurs, examiner les rejets et avertir que la fermeture effacera le bilan. Afficher ensuite le dernier état par source et les fiches courantes. Fermer un onglet n’a aucun effet sur une campagne.

### API proposée, préfixe `/api/v1`

| Appel | Responsabilité |
|---|---|
| `GET /runner-status` | Dernier signal de l’exécutant, disponibilité, capacités et motif de blocage expurgé. |
| `GET/POST /sources`, `PATCH /sources/{id}` | Registre, autorisations, limites, état et groupe. Contrôler les modifications d’un plan utilisé. |
| `POST /sources/{id}/authorize` | Confirmer le périmètre et les champs d’une source. Tout élargissement impose une nouvelle autorisation. |
| `POST /campaigns/preview` | Résoudre la sélection et présenter le coût estimé sans démarrer de collecte. |
| `POST /campaigns` | Accepter une opération typée, une sélection et une clé d’idempotence. Retourner 202 avec identifiant, ou le motif du refus. |
| `GET /campaigns/current` | Bilan, progression et anomalies de la seule campagne ouverte. |
| `POST /campaigns/{id}/cancel`, `/retry-failed`, `/close` | Commander une transition autorisée. Refuser la clôture tant qu’une tâche peut encore écrire. |
| `GET /publications`, `GET /publications/{id}` | Recherche paginée, tri stable et consultation des champs autorisés. |
| `POST /runner/claim`, `/runner/heartbeat` | Réserver une tâche pour une durée limitée, renouveler le bail et récupérer les demandes d’arrêt. |
| `POST /runner/jobs/{id}/batches`, `/finish` | Recevoir un lot puis un bilan de fin. Vérifier le jeton de tentative, les lots attendus et les compteurs. |

### Garanties à coder avant de planifier

- **Une campagne ouverte.** Contrainte en base et transaction commune aux départs manuels et programmés. Parcours nominal « prête → en cours → à examiner → clôturée ». L’annulation arrête les nouvelles prises, attend les confirmations ou l’expiration des baux, puis purge le suivi. Les fiches déjà validées restent visibles.
- **Connexion interrompue.** L’exécutant cesse de prendre du travail. Sans renouvellement du bail, il suspend les nouvelles requêtes et s’arrête au point sûr. Django indique « liaison perdue ». À la reconnexion, vérifier l’état avant reprise. Écarter les réponses tardives d’une tentative expirée ou d’une campagne fermée.
- **Livraison répétable.** Chaque lot indique version du contrat, campagne, tâche, tentative, identifiant de lot, empreinte et date UTC. Dans une transaction, enregistrer le reçu, les fiches et les compteurs. Acquitter après validation. Un lot identique déjà traité reçoit le même accusé. Une même clé avec un contenu différent provoque un conflit.
- **Identité métier.** Contrainte unique sur source, type et identifiant éditeur stable, sinon URL canonique validée. Remplacer uniquement par une observation valide plus récente. Préserver la dernière bonne valeur après erreur. Deux médias relayant une même annonce gardent deux fiches. Aucune suppression sur simple absence dans une liste.
- **Bilan vérifiable.** Compter les pages séparément des objets. Après exclusion des redélivraisons, objets reçus = nouveaux + modifiés + inchangés + rejetés + obsolètes. Séparer les doublons techniques écartés. Une page peut produire plusieurs publications.

## 6. Planifier après validation du mode manuel

**Règles confirmées.** L’administrateur crée des campagnes ponctuelles ou récurrentes, sur une source ou un groupe. Toute échéance manquée pendant l’arrêt du poste est ignorée. Une campagne manuelle reste ouverte jusqu’à clôture volontaire. Une campagne programmée se clôture automatiquement après un délai de revue.

### Écran « Planification »

- Créer, modifier, suspendre, réactiver ou supprimer une règle via `/api/v1/schedules`. Afficher le périmètre, les prochaines occurrences en heure marocaine, les sources exclues et les conflits prévisibles. Prévisualiser la prochaine exécution avant validation.
- Proposer une date unique ou une fréquence quotidienne, hebdomadaire ou à intervalle défini. Conserver l’heure civile et le fuseau `Africa/Casablanca`, calculer les instants d’exécution en UTC. Tester les changements de décalage. Pour une heure absente, sauter l’occurrence. Pour une heure répétée, lancer une seule fois au premier passage.
- Résoudre les membres du groupe au déclenchement et revérifier les autorisations. Une nouvelle source non qualifiée ne part jamais automatiquement. Une modification de groupe après lancement concerne la prochaine campagne.

### Règles d’exécution proposées

1. Un ordonnanceur unique sur le poste examine régulièrement les échéances. À l’initialisation ou après une veille, avancer directement à la première échéance future. Désactiver une règle ponctuelle manquée et indiquer son état courant. Ne créer aucun lot de rattrapage.
2. En fonctionnement normal, utiliser une précision à la minute. Verrouiller les règles arrivées à échéance, créer la campagne et avancer les échéances dans la même transaction. Une seconde instance accidentelle ne doit rien doubler. Partager le service de lancement avec l’API manuelle.
3. Regrouper les règles dues à la même minute en une campagne pour dédupliquer les sources. Si la liaison manque ou si une autre campagne est ouverte, ignorer l’occurrence sans mise en attente. Signaler le motif dans l’état courant de la règle. Cette extension du principe de non-rattrapage aux conflits reste une recommandation.
4. Démarrer la fenêtre de revue quand toutes les tâches programmées sont terminées ou en échec définitif. Proposer **15 minutes configurables** pour le pilote. Une reprise explicite avant clôture réinitialise ce délai à la fin du traitement. Au redémarrage, clôturer une revue programmée expirée après vérification de l’absence de tâches actives. Une campagne manuelle ne se ferme jamais sur minuterie.
5. En cas de coupure pendant une campagne, récupérer les tâches déjà engagées selon les règles de bail. Distinguer cette reprise d’une nouvelle occurrence manquée. Montrer à l’administrateur toute campagne interrompue qui requiert une décision.

**Exemple de recette.** Deux groupes contiennent la même source et sont programmés à 08 h 00. Une seule tâche la traite. Si le poste démarre à 08 h 20 après avoir été éteint, aucune tâche de 08 h 00 ne démarre. Si une collecte finit à 08 h 12 avec une revue de 15 minutes, le bilan reste visible jusqu’à 08 h 27. Une échéance de 08 h 20 serait alors ignorée selon la règle proposée. Montrer ce risque dès la configuration.

**Limite du pilote.** Le navigateur peut être fermé. Le poste, les services locaux, la liaison et Ubuntu doivent rester disponibles à l’échéance. Pour assurer des départs sans dépendre du poste, déplacer ultérieurement le backend, la base et l’ordonnanceur sur une infrastructure toujours active après étude de capacité.

## 7. Données, sécurité et qualité de livraison

### Données minimales

| Ensemble | Durée et contenu |
|---|---|
| Sources, groupes, domaines, plans actifs, calendriers | Configuration courante. Conserver seulement le curseur de progression nécessaire, la prochaine échéance et le dernier état opérationnel de chaque source. |
| Campagne, tâches, reçus de lots, compteurs | Temporaires jusqu’à clôture. Purge transactionnelle côté Django. Purger aussi les fichiers temporaires et files de l’exécutant. Après une coupure, nettoyer les tâches orphelines avant de reprendre. |
| Publications | Titre, URL, dates connues, langue, source, résumé ou extrait autorisé et champs métier validés. Aucun texte intégral, HTML, PDF, capture ou ancienne valeur dans la base produit. |
| Mesures | Santé et compteurs courants, motifs expurgés. Éviter les données de campagne dans les journaux persistants, caches, outils de télémétrie et sauvegardes. Tester l’absence de contenu résiduel avec une chaîne témoin synthétique. |

Prévoir des sauvegardes applicatives chiffrées limitées à la configuration et aux données courantes, avec durée approuvée avant activation sur corpus réel. Écarter les tables de suivi transitoire. Tester la restauration hors du réseau de collecte, calendriers désactivés, puis vérifier la fraîcheur des données et les retraits avant de reprendre.

### Contrôles de développement

- **Accès humain.** Une origine privée avec routage de l’API vers Django. Session Django, cookies HttpOnly, protection CSRF, contrôle des permissions côté serveur à chaque action, aucune inscription ouverte. HTTPS et cookies sécurisés pour tout accès réseau. Distinguer le compte de pilotage des privilèges de maintenance.
- **Entrées non fiables.** Valider les contrats et tailles des lots, refuser les champs hors schéma, rendre les extraits comme du texte. Traiter les instructions trouvées dans les pages comme du contenu sans autorité. Éviter prompts, secrets et réponses brutes dans les erreurs.
- **Qualité continue.** Tester les migrations sur PostgreSQL, les transactions concurrentes, la purge et la génération du contrat OpenAPI. Exécuter lint, typage, tests unitaires, construction Next.js et tests Playwright. Employer un exécutant simulé en CI et réserver la recette Ubuntu à un environnement privé volontairement activé.
- **Livraison réversible.** Déployer une version compatible du contrat des deux côtés, tester la santé puis ouvrir les lancements. En cas d’échec, désactiver le planificateur, arrêter la prise de tâches, réconcilier les résultats, couper le tunnel et restaurer l’adaptateur précédent. Tester les migrations de retour ou prévoir une restauration vérifiée avant changement destructif.

## 8. Plan de livraison et critères de passage

Traiter les lots dans l’ordre. À chaque fin de lot, présenter la démonstration, les tests réussis, les limites et la décision de passage. Les preuves de développement utilisent des exemples synthétiques sans constituer une archive des campagnes réelles.

| Lot | Travail prévu | Critère de sortie |
|---|---|---|
| 0. Relever l’existant | Vérifier sur Ubuntu les ressources, permissions, flux, scripts et formats. Rejouer la référence isolée. Prototyper le lancement sans privilège et la redirection restreinte. | Contrat documenté, preuve du trajet aller-retour, arrêt propre et procédure de retour arrière. Aucun lancement tiers. |
| 1. Créer le socle | Initialiser Django, PostgreSQL, Next.js, Compose, CI, compte administrateur, session et contrat OpenAPI. | Connexion et déconnexion depuis l’interface française. Accès anonyme refusé. Les deux projets du dépôt fonctionnent ensemble. |
| 2. Simuler le parcours complet | Registre, groupes, préautorisation, aperçu, lancement manuel, exécutant simulé, fiches et clôture. | Un double clic crée une campagne. Un lot rejoué ne double aucun compteur. Les fiches restent après clôture, le bilan disparaît. |
| 3. Connecter Ubuntu | Installer le service isolé et le tunnel. Valider les échanges, l’arrêt et la reprise sur deux sites synthétiques. Enchaîner découverte et extraction. | Première recette connectée ci-dessous réussie deux fois, dont une avec interruption. Aucun import manuel de fichier. |
| 4. Fiabiliser le mode manuel | Gérer les erreurs partielles, budgets, corrections, réponses invalides et dérives de structure. Tester la restauration. | Une source défaillante ne bloque pas l’autre. Les dernières valeurs valides sont préservées. La restauration ne lance aucune tâche. |
| 4 bis. [Confidentialité des flux](plan-confidentialite.md) | Isoler l’agent, limiter ses communications et contrôler le diagnostic. | [Recette](validation-confidentialite.md) validée sur Atlas. Découverte réelle bloquée jusqu’à qualification indépendante du trajet de collecte, du DNS et des droits de chaque source. |
| 5. Ajouter le calendrier | Règles ponctuelles et récurrentes, simulation horaire, reprise après veille, collisions et clôture automatique. | Horloge simulée et essai réel de départ différé réussis. Aucune échéance manquée rejouée ni source lancée deux fois. |
| 6. Qualifier la charge | Augmenter le corpus contrôlé par paliers de 2, 10, 25, 50 puis 100 sources. Séparer les mesures de découverte et d’extraction. | Mesurer durée, pages utiles, rejets, mémoire, swap et erreurs. Aucun dépassement des limites par domaine, doublon ou perte silencieuse. Arrêter au premier palier instable. |
| 7. Ouvrir le pilote marocain | Sélectionner quelques sources autorisées, vérifier le chemin réseau et les usages permis. Lancer d’abord manuellement puis activer leurs calendriers. | Contrôle humain d’un échantillon français et arabe, fraîcheur acceptable et ressources stables avant d’ajouter des sources. |

### Scénario de référence pour le lot 3

Préparer sur Ubuntu deux sites fictifs isolés, chacun avec une page de liste et deux publications. Une source publie en français, l’autre en arabe. Le nouveau jeu de recette prévoit **six pages et quatre fiches attendues**. Ce nombre de fiches est un objectif du nouveau test.

1. Enregistrer les deux sources et les préautoriser dans le profil de test. Vérifier qu’une troisième source inactive est exclue de l’aperçu.
2. Lancer depuis Next.js. Vérifier six pages distinctes lors de la découverte, deux propositions de plan contrôlées et l’extraction des quatre publications. Compter séparément les requêtes des deux phases.
3. Comparer les champs avec les valeurs attendues, contrôler le sens de lecture et la provenance. Fermer puis rouvrir le navigateur. Vérifier la continuité de l’exécution et clôturer manuellement.
4. Repartir de plans valides, modifier un titre et couper le tunnel après écriture d’un lot avant réception de son accusé. Reconnecter. Attendre quatre fiches courantes, une modification et trois fiches inchangées, sans double comptage. Vérifier que l’extraction ordinaire fonctionne sans Qwen.
5. Clôturer puis renvoyer un ancien résultat. Vérifier son refus, l’absence du bilan et de fichiers temporaires, la persistance du dernier état par source et des quatre fiches.

**Dimensionnement.** Un passage complet moyen représente 5 000 pages. À titre d’essai, une fenêtre de huit heures exige 625 pages utiles par heure. La fenêtre réelle reste à définir selon la priorité des sources. La réussite sur six pages ne garantit aucun débit à cette échelle.

### Décisions restantes avant exploitation réelle

- Choisir les premières sources, les périmètres autorisés et les objectifs de fraîcheur.
- Ajuster la fenêtre de revue et les budgets de collecte après mesure des conflits horaires.
- Fixer les seuils de suspension sur mémoire, activité de swap et espace disque à partir des mesures Ubuntu. Définir la rétention des sauvegardes et tester les objectifs de reprise.

### Références techniques de conception

- [Contrôles Django avant déploiement](https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/) et [authentification et autorisations Next.js](https://nextjs.org/docs/app/guides/authentication).
- [Redirection distante OpenSSH](https://man.openbsd.org/ssh#R) et [restrictions de redirection côté serveur](https://man.openbsd.org/sshd_config#PermitListen).
- [Protection des requêtes sortantes selon OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html) pour le contrôle des destinations de collecte.
- [Planification périodique Celery](https://docs.celeryq.dev/en/stable/userguide/periodic-tasks.html) si le traitement distribué devient nécessaire.
