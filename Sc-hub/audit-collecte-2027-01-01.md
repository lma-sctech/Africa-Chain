# SC-Hub · Audit de la chaîne de collecte

**1er janvier 2027 · Relevés à partir de 14 h 18 UTC, soit 15 h 18 à Casablanca · Pilote privé de développement**

[Annexe des 28 fiches au format CSV](audit-collecte-2027-01-01.csv) · [Cadrage produit](rapport-cadrage-sc-hub.md) · [Plan initial](plan-construction-sc-hub.md) · [Portail local](http://127.0.0.1:3170/)

## 1. Décision proposée

**Conserver l’architecture. Recentrer le développement sur une campagne réelle depuis le portail. Suspendre l’élargissement du catalogue tant que trois sources distinctes ne font pas le trajet complet.** La dérive principale concerne la fonction du système. L’équipe sait actuellement décrire une source, examiner ses droits, préparer un plan et tester un lecteur. Elle ne dispose pas encore d’une veille multisite opérationnelle.

Le serveur est joignable et le portail reçoit ses signaux. Les neuf publications visibles correspondent à une lecture manuelle du flux français de l’OMC, avec attribution. Le chemin automatique entre le bouton de lancement et ces neuf lignes n’a donc pas été démontré. La base ne conserve pas d’historique exhaustif des campagnes closes. Un compteur courant à zéro ne suffit pas à affirmer qu’aucune tentative n’a jamais existé.

| Question de décision | Réponse fondée sur les relevés |
|---|---|
| Peut-on lancer maintenant les 18 sources originales, les dix nouvelles ou un trio ? | Non. Zéro admissible sur 28. Même en retirant le motif réseau du calcul, les 28 restent bloquées par les droits et la validation technique. |
| A-t-on reconnecté le moteur historique de découverte multisite ? | Une nouvelle chaîne Docker assure le transport. L’ancien orchestrateur et ses spiders ne sont pas le moteur appelé par le portail. |
| Que peut collecter le portail en l’état du code ? | Des métadonnées RSS 2.0 ou Atom sur des flux compatibles et autorisés. Le HTML a un parcours de qualification distinct. Aucune campagne HTML en ligne avec ce transport. |
| L’IA est-elle nécessaire à la collecte courante ? | Non pour RSS et Atom. Qwen peut départager des plans HTML. L’analyse événementielle peut rester différée. |
| La confidentialité est-elle démontrée pour tout Ubuntu ? | Non. Des restrictions fortes existent sur le parcours dédié. Le reste de l’hôte, le navigateur et les autres conteneurs ont leurs propres trajets. Aucune garantie d’anonymat absolu. |
| Le système peut-il tourner seul pendant une absence ? | Non. Le poste porte le contrôle, la base et le tunnel. Le planificateur de campagnes réelles est suspendu. |
| Faut-il une refonte ? | Non à ce stade. Unifier les contrôles, rendre le déploiement reproductible et prouver la collecte priment sur une migration d’infrastructure. |

### Tableau de bord vérifié

| Mesure | Observation | Interprétation |
|---|---:|---|
| Fiches non archivées / dossiers | 28 / 28 | 18 du premier lot et 10 de Veille RSS |
| Dossiers en attente de revue | 28 | La présence d’une étude ne constitue pas sa validation |
| Collecte automatisée selon les dossiers | 22 à confirmer, 6 interdictions consignées | Classification interne, à réexaminer sur preuve nouvelle |
| Compatibilité documentaire | 17 non testées, 3 à qualifier, 8 incompatibles | Aucun dossier marqué validé |
| Rubriques enregistrées | 9 RSS, 5 HTML, 14 absentes | Aucun Atom enregistré. 19 fiches sans flux exécutable configuré |
| Décisions d’exécution | 0 accord, 0 version validée | 16 fiches avec droits en attente et 12 sans décision renseignée |
| Sources d’exécution / autorisées | 1 / 0 | OMC seule, indicateurs authorized et qualified à faux |
| Campagnes ouvertes / tâches / règles / marques de lecture | 0 / 0 / 0 / 0 | Rien en attente de traitement, aucun favori enregistré |
| Publications | 9 | Français, actualités, dates du 11 au 22 décembre 2026, toutes vues le 31 décembre, aucun extrait ni doublon source + URL |
| Compte actif | 1 | Membre du personnel Django, non superutilisateur |
| Disponibilité observée | Agent v2 et tunnel en ligne, sortie non vérifiée | Dernier état observé `blocked / unverified`. Aucune nouvelle sonde demandée pendant l’audit |

## 2. Méthode et niveau de preuve

- **Mesuré** sur Windows et Ubuntu. Connexion par l’alias SSH du projet, inventaire système avec et sans sudo, services, sockets, tâches, règles, réseaux, images, volumes, versions, empreintes, métadonnées des fichiers et ressources. Lecture de la base du portail avec transactions par défaut en lecture seule. Aucune lecture du texte des publications nécessaire.
- **Lu dans le code**. Composition Docker, lancement Windows, tunnel, scripts Ubuntu, agent, lecteur, Django, interface, modèles, tests et intégration continue. Les liens ci-dessous pointent sur les fichiers du répertoire de travail, qui peuvent évoluer.
- **Rejoué**. Tests Django sur PostgreSQL temporaire dans un projet Compose distinct, puis tests du moteur dans des conteneurs sans réseau externe. Les données de recette de ces tests n’entrent pas dans le portail.
- **Historique**. Les résultats précédents sont attribués à leurs comptes rendus. Ils ne valent pas nouvelle recette de janvier. Sur les contradictions, les observations actuelles priment. Par exemple [l’ancien état produit](problemes-produit.md) décrit encore 18 sources sans transport catalogue.
- **Limites**. Pas de collecte, de requête vers un éditeur, de relance de modèle ou de sonde tierce, de bascule réseau, de redémarrage, de modification du serveur, de changement de droits ou de restauration du portail. Pas d’inspection des secrets, du contenu des volumes tiers, des journaux privés ou de la console centrale Tailscale. Pas de test d’intrusion ni de certification juridique. L’inventaire porte sur l’hôte entier et les services identifiables, avec analyse approfondie de ceux liés à la récolte. Il ne certifie pas chaque paquet, processus transitoire, sauvegarde externe ou sortie possible.

## 3. Fidélité au projet de départ

| Engagement | État | Preuve et écart |
|---|---|---|
| V1 privée, collecte et stockage d’abord | Partiel | Portail, registre, schéma et bibliothèque présents. La chaîne de production de notices reste à prouver. |
| Django, Next.js, PostgreSQL sur le poste, exécution Ubuntu | Conforme | Six services locaux et agent distant observés. Le stockage applicatif dépend du poste. |
| Exécution Docker | Conforme pour les services | Tâche Windows et PowerShell assurent le démarrage. SSH, Tailscale, systemd et le filtrage sont des fonctions hôtes. Aucun environnement Python du poste n’est requis pour servir le portail. |
| Un administrateur, français, lecture bidirectionnelle | Partiel | Un compte actif, interface française, prise en charge linguistique et tests arabes. La bibliothèque réelle est exclusivement française. |
| Maroc, français et arabe d’abord | Écart important | 23 fiches déclarent le français, 7 l’anglais, 1 l’arabe, langues cumulables. La seule fiche arabe n’a pas de rubrique admissible. Priorités opérationnelles toutes normales. |
| Découverte puis extraction automatiques après préautorisation | Écart majeur | La validation HTML nécessite une liste et un article déjà identifiés, puis une confirmation. En campagne le lecteur accepte seulement un flux. |
| Saisie des URL, contrôle, classement, refus explicites | Avancé | Dossiers et rubriques versionnées. Les décisions documentaires et opérationnelles peuvent diverger. |
| Trois sources obligatoires pour la première recette réelle | Partiel | Le tirage pilote en demande trois. La sélection libre permet entre une et dix fiches, sans contrainte commune de trois domaines distincts. |
| 100 sources, 50 pages par passage en moyenne | Non démontré | 28 fiches, plafond de dix pages par tâche, un document en mode flux, une tâche active à la fois. Aucun test complet de 5 000 pages réelles. |
| Programmation ponctuelle et récurrente par groupe ou source | Suspendue | Modèle et horloge présents. Le serveur rejette le lancement programmé et l’interface le signale. |
| État courant sans texte intégral ni historique métier de campagnes | Globalement aligné dans le portail | Lignes mises à jour par URL, clôture destructive du bilan. Politique à compléter pour retraits, sauvegardes, traces techniques et fichiers historiques. |
| Séparation Africa-Chain, événements et publication ultérieurs | Conforme | Aucun transfert automatique détecté vers Public. La fusion d’événements et la publication restent hors V1. |

### Trajectoire et preuves à ne pas confondre

1. **SC-Hub-1 historique.** [Recette du 30 décembre](../Public/audit/05-sc-hub-validation/08-final-assessment.md) sur deux sites synthétiques de trois pages, deux passages réussis. Dernier passage de 7 min 25 s avec huit réponses Qwen complètes. Le HTTP 400 historique reste inexpliqué. Une réponse tronquée avec HTTP 200 et un refus simulé sont des incidents distincts.
2. **Premier portail.** [Recette locale](validation.md) avec données de test, campagne, reprise et programmation. Le banc de 900 pages en mémoire excluait plusieurs composants réels. Les résultats ne prédisent pas un débit externe.
3. **Durcissement et transport.** [Contrôles de confidentialité](validation-confidentialite.md) et [transport Ubuntu](transport-ubuntu.md). Le périmètre réseau s’est réduit aux flux pour l’exécution. Cette réduction a amélioré le contrôle mais a laissé la découverte HTML hors du chemin principal.
4. **Premier contenu réel.** [Pilote OMC](qualification-pilote.md) et [commande d’import](backend/hub/management/commands/import_wto_rss.py). Passage manuel, métadonnées seules, attribution « nouvelles de l’OMC ». L’import vérifie une enveloppe, une empreinte et un périmètre spécifique, sans créer une campagne du portail.
5. **Extension documentaire.** [Dix pistes supplémentaires](sources-rss-candidates.md) et [validation par URL](validation-flux-url.md). Ces ajouts ont enrichi le catalogue et les outils de contrôle. Ils n’ont débloqué aucune des 28 fiches.

## 4. Architecture réellement en service

```text
Windows, session de développement
  Navigateur → 127.0.0.1:3170 → Next.js → Django → PostgreSQL 17
                                 Horloge Django ↗
  Tunnel Docker → Tailscale → SSH Ubuntu, compte de service
  Nginx bridge → Django, uniquement les appels de l’agent
       ↑
       └── redirection SSH inverse depuis 127.0.0.1:18725 sur Ubuntu

Ubuntu
  Agent v2 sans réseau → socket local → relais hôte → tunnel inverse
                                                └→ Ollama local, si nécessaire
  Agent v2 sans réseau → socket local → lecteur sans réseau
                                          ↑ autorisations du relais
                                          ↓ socket de sortie
                                   pipe sur réseau interne → passerelle Tor → HTTPS
```

Les flèches représentent les dépendances, avec réponses dans le sens inverse. Tailscale sert au lien privé d’administration et de commande. La passerelle sert aux lectures autorisées. Le statut « direct » du lien Tailscale indique la liaison entre les machines. Il ne renseigne pas sur l’adresse vue par un éditeur.

### 4.1 Poste de développement

| Service observé | Fonction et dépendance |
|---|---|
| web | Next.js 16.5.3 construit en mode autonome. Seul port publié de SC-Hub, limité à la boucle locale. |
| api | Django 5.2.20, Django REST et Gunicorn, deux processus de travail. Migrations au démarrage. Registre, sessions, contrôles, réception et bibliothèque. |
| db | PostgreSQL 17, volume persistant local, réseau de données. Base de référence pour les fiches et publications. |
| clock | Commande Django toutes les cinq secondes. Expiration des tâches, bilan et signal de santé, même lorsque la programmation est suspendue. |
| bridge | Nginx interne sur 8080. Autorise cinq opérations POST de l’agent, limite le corps à 256 Kio, ne relaie qu’un ensemble restreint d’en-têtes. |
| tunnel | Client SSH dédié avec contrôle strict de clé hôte, clé montée en lecture seule et surveillance du lien. Démarre l’agent distant. |

Sources techniques — [Compose](compose.yaml), [pont](infra/bridge.conf), [superviseur SSH](infra/tunnel.py), [démarrage](infra/start.ps1), [ouverture de session](infra/logon.ps1), [configuration Django](backend/config.py).

La tâche Windows **SC-Hub - Dev** était en cours. Les six conteneurs étaient démarrés, l’API et la base saines. Les services Africa-Chain observés publiaient leurs ports éventuels sur la boucle locale uniquement. Le navigateur communique en HTTP local, avec session Django, contrôle CSRF et cookies SameSite stricts. Les accès du personnel utilisent IsAdminUser. L’agent utilise un jeton dédié. Les adresses privées et jetons ne figurent pas dans ce rapport.

**Conséquence produit** — fermeture de l’onglet et arrêt du PC ont des effets différents. L’agent peut terminer sans navigateur tant que le poste reste actif. Une veille autonome pendant l’arrêt de Windows nécessiterait un contrôle et un stockage toujours disponibles. Cette évolution n’est pas requise pour le pilote choisi.

### 4.2 Ubuntu, état système mesuré

| Élément | Relevé |
|---|---|
| Système | Ubuntu Server 26.04.1 LTS, Docker 29.10.2, 4 processeurs logiques, environ 28 heures depuis le démarrage |
| Charge au premier relevé | 0,44 / 0,33 / 0,14 sur 1, 5 et 15 minutes. Aucun service systemd en échec au relevé |
| RAM et échange | 6,7 Gio au total, 1,8 Gio utilisés, 4,9 Gio disponibles, 4 Gio d’échange dont zéro utilisé |
| Volume racine | 57 Gio, 24 Gio utilisés, 31 Gio libres et 44 % d’occupation rapportée |
| Docker | 21 images, 17 conteneurs dont 12 actifs, quatre volumes locaux, neuf réseaux. Images 10,43 Go, volumes 3,37 Go, cache de construction 515 Mo |
| Journalisation | Environ 91 Mo sous /var/log, dont un journal systemd mesuré séparément à 72,7 Mo. Ces volumes ne doivent pas être additionnés sans contrôle du chevauchement. |
| Horloge et entretien | chrony, cron, unattended-upgrades, journald, rsyslog, smartmontools, sysstat et tâches de maintenance observés. Leur présence ne prouve ni mise à jour complète ni sauvegarde applicative. |
| Administration | SSH, Tailscale, Fail2ban avec jail sshd, Glances et outils de développement distants. Glances et Ollama écoutent en boucle locale. SSH écoute sur les interfaces IPv4 et IPv6. |
| Filtrage | UFW actif, entrées et routage refusés par défaut, sorties autorisées par défaut. Règle SSH pour un sous-réseau /24. Service de filtrage SC-Hub actif et règle ciblée dans DOCKER-USER. Politique Tailscale centrale non contrôlée. |

Docker et Tailscale sont activés au démarrage, tout comme le filtrage spécifique et le minuteur de purge. La liaison effective de l’agent dépend toutefois de la session SSH. La mesure au repos ne constitue pas une preuve de capacité pendant une génération.

### 4.3 Inventaire des douze conteneurs actifs

| Conteneur | Réseau observé | RAM instantanée, environ | Utilité réelle |
|---|---|---:|---|
| sc-hub-runner | none | 42 Mio / 768 | Agent v2, Python 3.14.11, Scrapy 2.20.0, image feed-url-v1 |
| sc-hub-feed-reader | none | 23 Mio / 192 | Lecteur feed-url-v1, autorisations, vérification et validation URL |
| sc-hub-feed-relay | host | 21 Mio / 192 | Relais html-v4 vers API via SSH et vers Ollama. Point de confiance plus large que le lecteur |
| sc-hub-feed-pipe | tor-app interne | 20 Mio / 192 | Transfert depuis le socket du lecteur vers la passerelle configurée, image feed-transport |
| tor-gateway | tor-app interne et tor-egress | 63 Mio / 256 | Passerelle déclarée saine par Docker. Ce statut ne vaut pas sonde métier |
| proxy-monitor | tor-app interne | 17 Mio / 128 | Surveillance de la passerelle avec stockage local de traces |
| scrapy-tor | llm-internal et tor-app internes | 1,5 Mio / 1 Gio | Ancien environnement. Seuls docker-init et sleep observés |
| scrapy-engine | scrapy_default et scraping-llm non internes | < 1 Mio / 1 Gio | Ancien environnement, même constat. Pas de spider actif au relevé |
| ollama | bridge, scraping-llm et llm-internal | 391 Mio | Qwen 3.5 4B installé, modèle de 3,3 Go. Aucun modèle chargé selon ollama ps |
| infrastructure-postgres-1 | infrastructure interne | 41 Mio | PostgreSQL 16 distinct de la base du portail |
| infrastructure-redis-1 | infrastructure interne | 13 Mio | Redis 7, aucune dépendance du chemin Django observée |
| infrastructure-rustfs-1 | infrastructure interne | 132 Mio | Stockage objet, aucun raccordement du collecteur courant constaté |

Les quatre composants SC-Hub dédiés utilisent un utilisateur non privilégié, une racine en lecture seule et aucun mode privilégié. Le relais utilise néanmoins le réseau hôte. Aucun des douze conteneurs actifs n’est déclaré privilégié. Les trois services de données annexes et Ollama ne présentent pas de plafond mémoire inférieur à celui de l’hôte dans le relevé. Les volumes Docker correspondent à Ollama, Redis, PostgreSQL et RustFS. Les petits volumes ne prouvent pas que les données sont inutiles.

**Cinq conteneurs arrêtés** — anciens lecteurs avant mise à jour RSS et avant v4, ancien relais avant v4, sc-hub-diagnostic et sc-hub-local. Code de sortie 137, indicateur OOMKilled faux au relevé. Ce code ne démontre pas une saturation mémoire. Des répertoires de retour arrière existent aussi sous /root. Conserver le nécessaire jusqu’à vérification d’une restauration. Aucune suppression effectuée.

### 4.4 Trois implantations à distinguer

| Implantation | Contenu | Lecture d’audit |
|---|---|---|
| ~/sc-hub-1 | Spiders site_discovery et targeted_extraction, analyse structurelle, sc-hub-agent.py, campaign_manager.py, plan_validator.py, scripts réseau, tests | Prototype historique et composants réseau encore utilisés. Le projet Scrapy configure robots, une requête par domaine et une seconde de délai. Ces réglages ne pilotent pas le lecteur RSS actuel. |
| ~/sc-hub-pilot, /opt/sc-hub-runner et scripts système | Lots de construction et d’installation, versions intermédiaires, anciens fichiers Python, lanceur système et sockets | Environ 221 Mio de préparation et 148 Kio sous /opt/sc-hub-runner. Le processus courant est lancé dans Docker par le lanceur système. Modifier un ancien fichier sur disque ne change pas l’image active. |
| Sc-hub dans Africa-Chain | Sources du portail, contrôles, agent v2, lecteur, scripts de déploiement et tests | Référence de travail de la chaîne actuelle. Le chemin /opt/africa-chain sur Ubuntu occupe environ 4 Kio, sans déploiement du portail observé. |

Le moteur historique produit des fichiers de découverte, des analyses page par page et un plan. Le pipeline historique examiné dans [l’audit initial](../Public/audit/02-infrastructure/sc-hub.md) renvoie l’élément. Le nouveau moteur utilise les classes de parsing de Scrapy, des fonctions Python et des lots JSON vers Django. Installer Scrapy ou laisser les anciens conteneurs tourner ne relie pas automatiquement leurs sorties au portail.

### 4.5 Identité du code et capacité de reconstruction

- Comparaison SHA-256 des dix modules présents dans /app du runner avec le dépôt, concordance des dix. Vérifications distinctes du lecteur sur feed_transport, url_review, feeds et reader, concordance également. Les 17 fichiers Python de premier niveau de hub et config.py contrôlés dans l’image API correspondent aux fichiers locaux. Migration hub.0007_catalogue_reading appliquée.
- Empreintes abrégées de feed_transport.py — lecteur et agent `e9fb93a68dc4`, relais `299634580cdc`, pipe `4375782eb36a`. Les rôles nécessaires sont présents dans les extraits déployés examinés. Les différences reflètent des images successives et exigent une recette de compatibilité. Pas de comparaison binaire de l’application Next.js compilée.
- **Point de rupture de reproductibilité** — au relevé, Git suit zéro fichier sous Sc-hub. 170 fichiers non ignorés étaient non suivis avant rédaction, workflow [sc-hub.yml](../.github/workflows/sc-hub.yml) également non suivi. Le commit général relevé est `f319a10`. Le dépôt de ~/sc-hub-1 n’a aucun commit sur sa branche principale. Un clone du HEAD courant ne permet pas de reconstruire cet ensemble.
- Les scripts [de construction](infra/build-v2.ps1) et [de mise à niveau](infra/ubuntu/upgrade-feed-url.sh) existent. Le dernier script attend une base period-v1 et une version précise du lecteur. Le [lanceur source](infra/ubuntu/launch-feed.sh) vise une image antérieure, remplacée lors des mises à niveau. Documenter une installation depuis zéro et un manifeste des rôles, images et versions compatibles. Les fichiers .env et dossiers *.local sont ignorés. Vérifier les autres fichiers sensibles avant tout ajout Git.

## 5. Chemin complet d’une information

### 5.1 Du registre au droit de lecture

1. **Saisie** — [catalogue](backend/hub/catalogue.py). L’administrateur renseigne URL, éditeur, groupe, type, langues, priorité, pages, délai et éventuels extraits. Normalisation, détection des URL dupliquées, refus notamment des identifiants, paramètres et fragments. L’inscription HTTP peut exister, mais l’exécution exige HTTPS. Une modification concurrente est détectée par l’horodatage.
2. **Étude** — [Research](backend/hub/research.py). Rubriques, canaux, références, droits par usage, champs et questions. Une revue documentaire n’écrit pas l’autorisation. Le [chargeur standard](backend/hub/management/commands/import_research.py) lit research_data.json. Les dix dossiers de [research-rss.json](research-rss.json) ont été importés séparément. Prévoir explicitement ce second lot dans la reconstruction.
3. **Décision** — [qualification](backend/hub/qualification.py). État pending, allowed ou denied. Pour autoriser, une référence, une confirmation et une rubrique sont requises. Le périmètre est versionné. Les modifications pertinentes peuvent suspendre les droits et invalider une validation. Les suffixes gov.ma et europa.eu sont exclus. Cette liste de suffixes ne classe pas l’ensemble des organisations publiques.
4. **Épreuve technique** — la version validée doit égaler la version de la fiche. Une pièce de test autorisée peut servir hors ligne. Un accord d’utilisation de cette pièce ne vaut pas autorisation de requêter le site.
5. **Prévisualisation** — [pilot.py](backend/hub/pilot.py) calcule les blocages à partir des fiches, capacités réseau, formats, dates, droits et versions. L’aperçu renvoie les révisions de toutes les fiches sélectionnées. Le serveur les recalcule au lancement.

**Écart de contrôle important.** La validation distante [RSS](backend/hub/feed_url.py) et [HTML](backend/hub/html_review.py) consulte les incompatibilités et interdictions du dossier. Les fonctions blockers et reasons de la campagne ne consultent pas ces mêmes champs. La validation XML locale vérifie le périmètre et la confirmation du fichier, sans arbitrer le dossier. Une décision documentaire défavorable ou modifiée après qualification n’est donc pas à elle seule un verrou commun suffisant. Aucune collecte indue observée. Une même règle de refus explicite doit s’appliquer aux étapes qui ouvrent une requête, y compris s’il existe déjà une validation technique. Un jugement documentaire favorable ne doit jamais accorder automatiquement des droits.

### 5.2 Quatre parcours différents

| Parcours | Réseau et traitement | Résultat réel |
|---|---|---|
| XML local | [ValidateFeed](backend/hub/feed_validation.py) reçoit le XML fourni et confirmé, vérifie l’URL, le format, les liens et les champs | Métadonnées de validation sur la fiche. Aucune publication créée. |
| Flux par URL | [FeedRequest](backend/hub/feed_url.py) contrôle droits, dossier, version, identité du lecteur et sonde. [ReviewGate](runner/url_review.py) autorise robots.txt puis le flux enregistré. Une décision par étape, délai de 1 à 45 secondes. | Analyse en mémoire sur Ubuntu. Retour du nombre de notices retenues ou d’une catégorie d’erreur. Aucun lien d’article suivi. |
| Qualification HTML | Liste et article fournis ou, si autorisés, robots.txt puis liste et article lié. [Moteur HTML](runner/html_review.py) propose des sélecteurs et rejoue une extraction. Qwen départage plusieurs candidats sur statistiques. | L’administrateur confirme le plan. Une modification des sélecteurs peut réinitialiser les droits. Le transport de campagne ne passe pas pour autant en mode HTML. |
| Campagne RSS ou Atom | Une permission temporaire par tâche, lecture du seul chemin enregistré, parsing, envoi d’un lot à Django puis clôture de la tâche | Seul parcours générique actuel destiné à alimenter Publications en ligne. L’import OMC est une commande distincte. |

Un échantillon HTML fourni localement transite temporairement dans /dev/shm, avec fichier privé et minuterie de suppression de 20 secondes. Les tickets de revue et signaux de santé sont séparés. Le délai d’usage d’un ticket ne démontre pas la suppression physique de chaque fichier après arrêt brutal. Vérifier le nettoyage après incident.

### 5.3 Démarrage et exécution distribuée

- [Interface de sélection](frontend/app/catalogue-preview.tsx). Le mode pilote mélange puis trie par priorité d’exécution et retient au plus trois fiches. Les priorités P1, P2 et P3 du dossier ne participent pas à ce tri. Toutes les priorités d’exécution étant normales, aucun éditeur n’est actuellement favorisé par le moteur. La sélection manuelle exige que toutes les fiches choisies passent.
- [Orchestration](backend/hub/services.py). Transactions PostgreSQL et verrou consultatif sérialisent les décisions. Une campagne ouverte à la fois. Clé d’idempotence pour le lancement courant. Le serveur crée une tâche par fiche et mémorise son périmètre. Le choix automatique de trois est transformé en liste d’identifiants. Le serveur ne conserve pas une contrainte métier générale de trois sources au lancement libre.
- [Agent](runner/agent_v2.py). Il interroge Django toutes les trois secondes environ au repos. Une tâche running à la fois, bail de 45 secondes, battement toutes les six secondes. Contrôles au retrait, pendant les échanges et à la livraison. Une coupure prolongée expire la tâche. La relance des échecs est manuelle. L’arrêt est coopératif, sans annulation rétroactive de ce qui a déjà été reçu.
- [Lecteur](runner/reader.py) et [transport](runner/feed_transport.py). Le relais enregistre un manifeste lié au jeton. Le lecteur borne les chemins, le nombre de lectures, l’usage unique et la cadence par hôte en mémoire. La campagne RSS n’autorise qu’un chemin. Les refus, dépassements et erreurs de transport interrompent le traitement. L’agent ne choisit pas librement un nouvel hôte.
- **Différence à corriger avant ouverture** — le parcours de validation par URL vérifie robots.txt. Le manifeste de campagne ne contient que le chemin du flux et download appelle directement fetch. Aucun contrôle de fraîcheur d’une décision robots commune à la campagne n’a été identifié. Les horloges de cadence ReviewGate et Registry sont également séparées. Il faut tenir compte de l’ensemble des requêtes pour le quota éditeur, y compris après redémarrage et entre deux parcours.
- **Retour** — contrôle du lot, décompte, empreinte et écriture atomique. Une livraison identique déjà acceptée ne crée pas de doublon dans la même tâche. Si le lot est enregistré avant perte de la confirmation finale, le marqueur delivered permet de finaliser sans le relire. La clôture supprime le bilan et les tâches. La clé de campagne ne protège donc pas indéfiniment contre un nouveau lancement après clôture.

### 5.4 Ce que le lecteur sait effectivement extraire

Le [parseur partagé](backend/hub/feeds.py) vérifie RSS 2.0 ou Atom, XML UTF-8, taille maximale de 512 Kio et 1 à 500 entrées. Les entités externes, DTD, références de base XML et accès réseau du parseur sont écartés. Le [transport](runner/feed_transport.py) exige HTTP 200, un type XML accepté et aucune compression du corps. Redirections et contenus HTML ne sont pas suivis.

| Règle | Effet observé ou déduit du code |
|---|---|
| Une rubrique de flux, préfixe d’articles non racine | Formats mixtes et articles directs à la racine refusés. Les liens vers un autre domaine et les chemins encodés avec le signe pourcentage posent problème. |
| Titre simple de 1 à 240 caractères, langue FR/AR/EN autorisée, date exploitable | Un XML valide pour l’éditeur peut rester incompatible avec SC-Hub. Pas de détection linguistique de secours. |
| Vérification de toutes les entrées avant filtrage | Une seule entrée invalide ou hors périmètre peut invalider le lot entier, même si elle ne concerne pas la période demandée. |
| Doublons par chemin | Les doublons identiques sont regroupés. Deux versions contradictoires dans le même flux sont refusées. |
| Sans période | Les dix premières notices distinctes dans l’ordre reçu sont retenues. Cet ordre n’est pas nécessairement chronologique. |
| Avec période | Conversion à Casablanca, bornes inclusives, tri décroissant, dix notices maximum. Les valeurs scanned, matched et starts_late décrivent une partie de la couverture. |
| Fuseau | Sans période, date civile de l’horodatage source. Avec période, date de Casablanca. Le même article proche de minuit peut changer de date selon le mode. Normaliser avant écriture. |
| Métadonnées | Titre, URL, langue, date, type et source par relation. Extrait vide en mode flux. Aucun texte intégral, aucune synthèse Qwen. |

**Dix jours ne signifie pas dix résultats exhaustifs.** La fenêtre demandée le 31 décembre était du 22 au 31 décembre inclus. Une fenêtre glissante de dix jours au 1er janvier serait du 23 décembre 2026 au 1er janvier 2027. Chaque passage lit la version courante d’un flux, sans remonter ses archives. Même si starts_late vaut zéro, des trous sont possibles. Une campagne de trois flux fournit au maximum 30 notices, une de dix au maximum 100. Une notice existante rafraîchie ne représente pas une nouvelle publication.

### 5.5 Ce que fait réellement Qwen

Le [module catalogue](runner/catalogue.py) retourne le résultat du parseur dès qu’un flux est détecté. Il n’appelle pas Qwen pour ce chemin. Sur HTML, les sélecteurs viennent de règles locales et de la configuration. Le modèle peut choisir un indice à partir de statistiques de candidats. Le code refuse une réponse incomplète ou un indice hors plage. Le parcours HTML exige déjà une rubrique et un article liés. La pagination n’est pas parcourue dans la boucle de campagne observée.

L’analyse page par page suivie d’une synthèse globale du prototype n’a pas été transposée au flux actuel. Pour une V1 de collecte, cette économie de calcul est justifiée. Le manque produit est l’absence d’une découverte puis extraction HTML opérationnelle sur des sources préautorisées. Réintroduire une synthèse de chaque article n’est pas nécessaire pour y remédier.

## 6. Registre de décision des 28 sources

Les termes « Interdit », « Non testée » et « Incompatible » reproduisent les appréciations des dossiers internes à la date du relevé. Une incompatibilité peut tenir au transport, au périmètre ou aux conditions étudiées. Elle n’établit pas à elle seule une interdiction juridique. Le tiret désigne une rubrique non configurée. Les langues sont celles déclarées dans les fiches. La priorité affichée est documentaire.

| ID | Source | Langues | Priorité | Automatisation | Compatibilité | Rubrique enregistrée |
|---:|---|---|---|---|---|---|
| 2 | World Steel Association | EN,FR | P2 | À confirmer | Non testée | HTML `/media/press-releases/2026/` |
| 3 | SteelOrbis | FR | P3 | Interdit | Incompatible | — |
| 4 | Fastmarkets | FR | P3 | Interdit | Incompatible | — |
| 5 | Organisation mondiale du commerce (OMC) | FR | P1 | À confirmer | À qualifier | RSS `/library/rss/latest_news_f.xml` |
| 6 | International Trade Centre (ITC) | FR | P2 | À confirmer | Non testée | — |
| 7 | Organisation mondiale des douanes (OMD) | FR | P1 | À confirmer | Non testée | HTML `/fr/media/newsroom/2026.aspx` |
| 8 | Organisation maritime internationale (OMI) | FR | P1 | À confirmer | Incompatible | — |
| 9 | UNCTAD | FR | P1 | À confirmer | Non testée | — |
| 10 | BIMCO | EN,FR | P2 | À confirmer | Non testée | HTML `/news-insights/press-media/` |
| 11 | Agence Nationale des Ports (ANP) | FR | P1 | À confirmer | Non testée | — |
| 12 | Tanger Med | FR | P1 | Interdit | Incompatible | — |
| 13 | Marsa Maroc | FR | P1 | À confirmer | Non testée | HTML `/fr/actualites` |
| 14 | International Energy Agency (IEA) | EN,FR | P2 | À confirmer | Non testée | HTML `/news/` |
| 15 | International Renewable Energy Agency (IRENA) | FR | P1 | À confirmer | Incompatible | — |
| 16 | Supply Chain Digital | FR | P3 | Interdit | Incompatible | — |
| 17 | Logistics Management | FR | P2 | À confirmer | Incompatible | — |
| 18 | CSCMP | FR | P2 | À confirmer | Non testée | — |
| 19 | UNCTAD – TRAINS | FR | P3 | À confirmer | Incompatible | — |
| 20 | Le Matin | FR | P2 | À confirmer | Non testée | RSS `/rssFeed/4` |
| 21 | MarineLink | EN | P3 | Interdit | Non testée | RSS `/news/rss` |
| 22 | Supply Chain Dive | EN | P3 | Interdit | Non testée | RSS `/feeds/news/` |
| 23 | Banque des règlements internationaux | EN | P1 | À confirmer | Non testée | RSS `/doclist/all_pressrels.rss` |
| 24 | Les Inspirations ÉCO | FR | P2 | À confirmer | Non testée | RSS `/feed` |
| 25 | Médias24 | FR | P2 | À confirmer | Non testée | RSS `/feed/` |
| 26 | Africanews | FR | P2 | À confirmer | Non testée | RSS `/feed/rss` |
| 27 | Hespress اقتصاد | AR | P3 | À confirmer | À qualifier | — |
| 28 | Connaissance des Énergies | FR | P3 | À confirmer | À qualifier | — |
| 29 | SteelOnTheNet · Insights | EN | P1 | À confirmer | Non testée | RSS `/insights/steel-insights.xml` |

### Décisions par famille

- **Ne pas inclure automatiquement** les six fiches classées interdites dans le dossier, même si un flux a été saisi. SteelOrbis, Fastmarkets, Tanger Med, Supply Chain Digital, MarineLink et Supply Chain Dive. Une éventuelle dérogation doit être documentée et réévaluée.
- **Neuf flux enregistrés ne donnent pas neuf candidats équivalents.** Deux portent les restrictions précédentes. Les sept autres gardent des droits à confirmer. Parmi eux, l’OMC, la BRI et SteelOnTheNet constituent trois pistes techniques documentées de formats proches. Elles ne sont ni autorisées en campagne ni représentatives à elles seules du Maroc bilingue.
- **Cinq périmètres datés** — worldsteel, OMD, OMC, Médias24 et Africanews. Les chemins enregistrés contiennent 2026 ou news26_f. Avant de modifier quoi que ce soit, comparer des exemples officiels des deux millésimes. Un flux mixte peut contenir des entrées de décembre et janvier. Remplacer aveuglément 2026 par 2027 risque d’exclure les anciennes entrées et d’invalider tout le lot.
- **Chemins marocains** — Le Matin dispose d’une rubrique Économie. Les Inspirations ÉCO associe un flux général au préfixe Business. Médias24 a un préfixe annuel. Pour Hespress, le chemin du fil et celui des articles sont deux questions différentes. Aucun préfixe de détail satisfaisant n’a été établi. La seule présence d’un fil arabe ne valide pas la lecture bilingue.
- **HTML** — worldsteel, OMD, BIMCO, Marsa Maroc et AIE ont une rubrique. Aucune de ces cinq fiches n’a de version validée. Un test HTML réussi ne lèverait pas le verrou feed_required du transport courant.
- **Sans rubrique** — 14 fiches. Le contrôle élémentaire de qualification n’en signale que 13 par le motif section, car une URL de base avec chemin peut éviter ce motif. La prévisualisation complète ajoute le quatorzième, UNCTAD ID 9. Aligner l’onglet Sources et la campagne sur un seul calcul.

[Annexe exploitable](audit-collecte-2027-01-01.csv) · [Qualification initiale](qualification-18-sources.md) · [Catalogue réel](qualification-catalogue-reel.md) · [Qualification HTML](qualification-html.md) · [Sources RSS](sources-rss-candidates.md)

## 7. Données, qualité et interface

### Rôle des tables et conservation

| Objet dans [models.py](backend/hub/models.py) | Données conservées et conséquences |
|---|---|
| Site | Référentiel opérateur, URL unique, classification, rythme, périmètre, droits et validation versionnée. L’archivage doit être distingué de l’effacement des publications. |
| Research | Dossier documentaire courant, révision, corrections et décision. Peut être mis à jour indépendamment du droit opérationnel. |
| Source | Objet d’exécution lié au site. Son statut est le dernier état. Les indicateurs authorized et qualified ne sont pas une image fiable de toutes les conditions d’admission. |
| Campaign et Job | Un bilan courant, périmètre, tentatives, compteurs et empreinte. La clôture entraîne la suppression des tâches associées. L’absence d’historique est voulue, mais rend difficile une reconstitution ultérieure. |
| Publication | Unicité par source et URL, mises à jour sur place, dates de dernière observation et modification. Pas de version précédente ni dédoublonnage d’un même événement entre éditeurs. |
| Reading | Favori et lu par utilisateur. Aucune marque au relevé. Les préférences persistent indépendamment de la campagne. |
| Schedule, Health et Agent | Règles, derniers signaux et tickets. Les signaux sont remplacés. Une date de réception n’est pas nécessairement l’heure de mesure du serveur. |

Le comportement de [store_publications](backend/hub/services.py) conserve la dernière version **par URL rencontrée**. Une disparition du flux n’efface pas la publication. C’est raisonnable pour un flux glissant, mais la durée de conservation des fiches, les corrections d’URL, le retrait par un éditeur, l’expiration d’un droit et les copies de sauvegarde doivent être explicités. Le dernier état par URL peut croître sans limite. Les publications héritent de plusieurs informations par jointure avec la fiche actuelle. Un changement d’identité d’un site déjà utilisé exige de préserver l’origine de ses anciennes notices.

L’attribution de l’OMC est renseignée au niveau Source. La création générique dans launch renseigne la clé et le groupe, sans transposer automatiquement une obligation particulière d’attribution du dossier. Avant l’ouverture, exiger une attribution vérifiable quand elle est requise, y compris dans les vues de lecture et les futurs exports.

### Expérience de l’administrateur

| Vue | Ce qui existe | Limite opérationnelle et évolution minimale |
|---|---|---|
| [Vue d’ensemble](frontend/app/page.tsx) | Statut, campagne et tableaux actualisés toutes les quatre secondes quand la page est visible | Distinguer liaison, vérification temporaire, sources admissibles et publications réellement livrées par le portail. |
| [Sources](frontend/app/catalogue.tsx) | Saisie, édition, archive, qualification, [dossier](frontend/app/research.tsx) | Présenter pour chaque blocage une raison unique, une preuve et la prochaine action, sans fusionner droits et compatibilité. |
| [Campagne](frontend/app/catalogue-preview.tsx) | Sélection, tirage pilote, dates et prévisualisation | Afficher le nombre de domaines distincts, la portée réelle des flux et les exclusions. Ne pas présenter une fenêtre demandée comme couverte. |
| [Publications](frontend/app/library.tsx) | Filtres, tri, lecture, favoris, liens et contenu bilingue | Les données sont chargées intégralement. Déporter filtrage, recherche et pagination vers Django. Signaler les liens qui quittent le portail. |
| [Planification](frontend/app/ui.tsx) | Statut du pilote manuel, modèle et horloge existants | La suspension est réelle. Services.selected ne renvoie pas de sélection exploitable et launch refuse scheduled. |
| [Infrastructure](frontend/app/infrastructure.tsx) | Interrogation toutes les dix secondes. CPU, mémoire disponible, disque, Scrapy, Ollama, Qwen, liaison et contrôle réseau | Scrapy détecté signifie module installé. Qwen ready signifie modèle présent. Aucun ne prouve qu’un flux ou un spider est en cours. |

**Risque de charge déjà visible dans le code.** [dashboard](backend/hub/api.py) sérialise toutes les publications à chaque actualisation de la page authentifiée, indépendamment de l’onglet. À 10 000 notices, 15 interrogations par minute représentent jusqu’à 150 000 notices sérialisées par minute pour un seul navigateur visible. C’est une projection arithmétique, sans mesure de latence. Séparer un bilan léger, une liste paginée côté serveur et un détail à la demande. Mesurer taille des réponses, temps au 95e centile et requêtes SQL avant d’ajouter des index.

**Programmation.** [planning.py](backend/hub/planning.py) prévoit ponctuel, quotidien et hebdomadaire, fuseau Africa/Casablanca, échéances manquées ignorées au premier passage ou après une interruption de plus de 30 secondes. La fenêtre de revue prévue pour les campagnes programmées est de 15 minutes. Le code historique sélectionne Source.authorized tandis que la collecte manuelle part de Site. Ne pas simplement réactiver l’ancien aiguillage. Utiliser la même prévisualisation, la même politique réseau et les mêmes contrôles de droit que pour le manuel. La cadence métier de passage et le délai entre requêtes doivent rester deux paramètres différents.

## 8. Confidentialité, sécurité et exploitation

### Ce qui est établi, et ce qui reste à prouver

| Domaine | Preuve disponible | Limite ou action |
|---|---|---|
| Administration | Pour la configuration SSH évaluée, mot de passe SSH et connexion root désactivés. Compte runner contraint à une commande forcée, authentification par clé, sans terminal ni agent transféré, redirection distante limitée à la boucle locale sur 18725 | La politique Tailscale « ce PC uniquement » n’a pas été relue dans la console. Le réseau local autorisé par UFW couvre un sous-réseau. Vérifier séparément l’accès d’administration et celui du compte de service. |
| Isolement de collecte | Agent et lecteur en réseau none, sockets, pipe interne, passerelle séparée, TLS avec validation de certificat. Transport dédié limité au flux du manifeste | Le relais utilise host. L’ancien moteur et Ollama disposent aussi de réseaux non internes. Un réseau non interne indique une possibilité de routage à examiner, pas une preuve de fuite. |
| Sonde indépendante | [Policy.check](runner/feed_transport.py) vérifie une réponse HTTPS du service de contrôle indiquant une sortie Tor et une adresse globale. Verdict lié à une instance du lecteur et à un identifiant de contrôle, durée maximale 300 s | L’adresse de sortie est visible du service. Aucune vérification éternelle de route, de DNS ou d’identité. Le dernier état non vérifié ne démontre pas une panne. |
| Indicateurs du portail | [privacy.state](backend/hub/privacy.py) déduit dns_verified, direct_access_blocked et outbound_policy_active de la même preuve positive | Ils ne sont pas trois mesures indépendantes. Renommer les indicateurs ou produire des preuves distinctes. Les [anciennes mesures](validation-confidentialite.md) n’observaient le DNS que dans l’espace du lecteur. |
| Lectures des éditeurs | Requêtes HTTPS, agent logiciel fixe SC-Hub/2.0 et connexion fermée après lecture. Pas de cookie ou de jeton applicatif du portail transmis dans fetch | Le site voit les horaires, chemins, en-têtes et adresse de sortie. La corrélation d’activité reste possible. Aucun anonymat absolu ne peut être déduit du protocole. |
| Navigation humaine | Les liens de la bibliothèque utilisent notamment no-referrer et ouvrent un nouvel onglet | Le clic déclenche la navigation depuis le navigateur du PC, hors du lecteur Ubuntu. Le dossier documentaire contient aussi des liens externes. Ajouter un avertissement explicite. |
| Traces | Trois composants du transport sans journal Docker, runner avec journal local borné, pont sans journal d’accès. Purge technique quotidienne configurée à 30 jours pour un périmètre spécifique | Journaux système, traces du proxy, sauvegardes, données historiques, journaux des éditeurs et historique du navigateur ont des cycles de vie distincts. Aucune preuve d’effacement global. |
| Santé | [Mesures](runner/metrics.py) mises en cache dix secondes, rafraîchissement par l’agent. [Monitor](backend/hub/monitor.py) traite des signaux typés | Le disque mesuré est celui visible à la racine du conteneur, la RAM est disponible et le CPU vient de /proc. Ces données ne décrivent pas les limites de chaque conteneur. |

### Constats de sécurité à traiter indépendamment des sources

**S1 · Prioritaire — tâche de maintenance privilégiée.** Le minuteur sc-hub-trace-purge est actif, son dernier résultat est positif. Le service système n’a pas de User explicite, DynamicUser est désactivé et la commande exécutée pointe vers un script appartenant au compte de développement dans son répertoire personnel. Le wrapper lance ensuite un conteneur non privilégié, ce qui ne protège pas la phase de démarrage du wrapper. Déplacer le code de maintenance sous gestion système, protéger tous les répertoires parents et limiter le service aux ressources nécessaires. Vérifier ensuite que le compte applicatif ne peut pas modifier le code exécuté par le service et que la purge conserve le même périmètre. Aucun test offensif réalisé.

**S2 · Prioritaire — secret d’administration communiqué dans la conversation.** Le secret transmis précédemment a permis les contrôles sudo de cet audit. Le considérer comme exposé. Le renouveler depuis une session de confiance et vérifier les accès autorisés sans interrompre le lien par clé. Aucun secret n’a été recopié dans le rapport ou son annexe. La désactivation du mot de passe pour SSH ne remplace pas ce renouvellement.

**S3 · Continuité.** Deux fichiers de sauvegarde locale de base ont été trouvés dans backup.local, datés des 30 et 31 décembre. Leur contenu et leur restaurabilité actuelle n’ont pas été validés. [restore.ps1](infra/restore.ps1) teste quatre tables et leurs comptes, avec copie éphémère. Il ne couvre pas l’ensemble des dossiers, comptes, marqueurs et dépendances. Concevoir une restauration cohérente du seul état autorisé, tester les relations et l’absence de tâches rejouées. Ne pas restaurer tels quels les jetons, sondes et autorisations temporaires.

**S4 · Traces historiques.** Le répertoire de tests de l’ancien projet contient 157 fichiers JSON, celui de Scrapy 15 fichiers JSON, dont des noms associés à discovery, campaign et targeted. Le contenu n’a pas été lu. Ces fichiers ne prouvent ni que le portail contient encore Atlas ni que les fichiers sont tous fictifs. Dresser un inventaire par finalité, propriétaire, conservation et suppression validée. Les deux environnements ne doivent pas être confondus.

### Contraintes de temps à intégrer à la conception

| Paramètre | Durée observée dans le code |
|---|---:|
| Interrogation de travail à vide | Environ 3 s |
| Horloge de gestion | 5 s |
| Battement d’une tâche | 6 s |
| Prise en charge initiale d’une revue | 20 s |
| Agent en ligne / fraîcheur host et isolation | 30 s / 35 s |
| Bail de tâche renouvelable | 45 s |
| Revue locale / distante selon indicateur remote | 180 s pour les tickets sans indicateur remote, dont le flux URL actuel, et 360 s pour le HTML distant |
| Validité de la preuve de sortie | 300 s, sans prolongation par simple battement |
| Fenêtre de clôture programmée prévue | 15 min |

Une série peut commencer avec une preuve presque expirée. Un renouvellement du bail ne renouvelle pas cette preuve. Le traitement séquentiel peut alors se terminer partiellement ou refuser une livraison. Mesurer le temps restant avant lancement, suspendre proprement en cas d’expiration, demander une nouvelle vérification et reprendre les seules tâches nécessaires. Aucune ouverture en cas d’échec du contrôle.

## 9. Vérifications rejouées et valeur de la preuve

| Essai du 1er janvier | Résultat | Ce qu’il ne démontre pas |
|---|---|---|
| [Suite Django](compose.atlas.yaml), projet temporaire schub-audit-0101, PostgreSQL en mémoire | 65 tests réussis en 14,664 s. Base de test détruite et projet arrêté | Compatibilité d’un éditeur ou accord de collecte |
| [Runner v2](tests/runner_v2.py) | 5 tests réussis | Débit de l’agent distant sous charge |
| [Relecture HTML](tests/html_runner.py) et [contrôle des autorisations](tests/review_gate.py) | Relecture, garde URL, RSS et Atom réussis | Campagne HTML en ligne et appel réel du modèle |
| [Travailleur de flux](tests/feed_worker.py) | Cas français, arabe et anglais réussis, dont lot vide après filtrage | Langues réellement fournies par les éditeurs |
| [Tests TLS locaux](tests/feed_tls.py) | 5 tests réussis, dont refus de redirection, autorité non approuvée et identité incorrecte | Itinéraire de sortie réel vers une source |
| Base vivante, comparaison des fichiers et état Ubuntu | 28 lignes annexées, neuf notices, aucun doublon source + URL, services et contrôles relevés | Historique complet et absence de toute fuite |

Les cinq scripts du moteur ont été exécutés avec les sources locales montées en lecture seule, image catalogue-v2 et réseau Docker désactivé. La suite Django n’a pas été exécutée contre la base du portail. Le navigateur, le parcours à trois éditeurs, les coupures, la reprise après redémarrage et les tests de charge ne sont pas rejoués dans cet audit. Le [workflow CI](../.github/workflows/sc-hub.yml) devrait utiliser explicitement la cible de tests. L’image runtime [exclut les tests Django](backend/Dockerfile), alors que le workflow lance test hub sur le service API. Rendre bloquante une découverte de zéro test.

### Capacité et données à mesurer

- La cible finale de 100 sources × 50 pages représente 5 000 documents par passage complet. À charge purement séquentielle, avec 49 intervalles de dix secondes par source, l’attente théorique seule représenterait 49 000 secondes, soit 13 h 36 min 40 s. C’est un scénario HTML hypothétique, excluant temps de réponse, É/S, contrôles, modèle et erreurs. Le moteur courant ne sait pas réaliser ce passage.
- Les 18 fiches initiales demandent 50 pages chacune dans leur configuration. Les dix nouvelles en demandent une. Le plafond du pilote ramène une fiche à dix pages maximum et le mode flux lit une seule réponse métier. Les requêtes de qualification sont un budget supplémentaire à prévoir.
- La mémoire disponible mesurée au repos est confortable pour ce relevé. La [recette historique](../Public/audit/05-sc-hub-validation/08-final-assessment.md) a déjà rapporté 171 Mio disponibles et un autre relevé avec 2 459 Mio de swap utilisés. Conserver une seule inférence à la fois jusqu’à mesure de la marge. Ne pas extrapoler un besoin de Qwen à partir du nombre de flux.
- Mesurer par campagne les temps d’attente et de traitement, nombre de lectures, notices examinées, admissibles, plafonnées, rejetées, nouvelles, modifiées et inchangées. Afficher le motif et le stade des erreurs. Aujourd’hui l’agent réduit largement les erreurs en « Analyse impossible » ou « Extraction invalide », y compris pour des problèmes de transport. Conserver uniquement le bilan courant et le dernier état source.

## 10. Feuille de décision et de correction

L’ordre ci-dessous est une recommandation issue de l’audit. Les priorités P0 à P2 de ce chapitre sont celles des travaux, distinctes des priorités documentaires du catalogue.

| Ordre | Travail proposé | Responsable logique | Critère de sortie mesurable |
|---|---|---|---|
| P0.1 | Renouveler le secret communiqué et sécuriser la tâche de purge | Administration Ubuntu | Accès par clé conservé, nouveau secret géré hors conversation, code privilégié et parents sous contrôle système, purge vérifiée sur périmètre prévu |
| P0.2 | Mettre le travail sous contrôle de version et contrôler la restauration | Développement et exploitation | Revue des fichiers hors secrets, instantané Git identifié, images et rôles associés, restauration isolée des 28 sites, 28 dossiers, 9 notices et relations à la date de référence |
| P0.3 | Une décision commune pour URL, dossier, droits, version, blocage, validation, cadence et réseau | Backend et lecteur | Toute révocation ou incompatibilité effective arrête les futures lectures. Aucune autorisation issue de la seule revue. Tests de refus identiques depuis Sources et Campagne |
| P0.4 | Rendre cohérents robots, quotas et fraîcheur de sortie | Agent et exploitation | Compteur commun par hôte, vérification de règles datée selon politique, refus des redirections, sonde expirée traitée sans sortie directe ni duplication, indicateurs DNS honnêtes |
| P0.5 | Qualifier trois éditeurs distincts, d’abord dans les neuf flux existants | Responsable éditorial et administrateur | Trois références d’usage applicables, mode d’accès, champs, attribution, intervalles et périmètres explicites. Trois validations techniques sur les révisions courantes |
| P0.6 | Recette réelle depuis l’interface | Produit et QA | Trois sources livrées, trois preuves de provenance et relecture idempotente. Aucun import manuel nécessaire |
| P1.1 | Rétablir l’objectif Maroc FR/AR et la découverte HTML pour les sources compatibles | Produit et moteur | Une source arabe et une française réellement lues. Sur une source HTML préautorisée, découverte, test, extraction et publication sans script manuel, revue sur exception |
| P1.2 | Clarifier couverture, dates et attribution | Backend et bibliothèque | Même date avec ou sans période, millésimes mixtes couverts selon droits, troncature visible, attribution obligatoire affichée, pas de promesse d’exhaustivité sans archives |
| P1.3 | Pagination serveur, statuts fiables et tests de charge | Frontend et backend | Actualisation du tableau de bord sans télécharger la bibliothèque entière, mesures à 1 000 et 10 000 éléments en environnement isolé |
| P1.4 | Réactiver la planification après réussite manuelle | Backend et QA | Essais ponctuel, quotidien, hebdomadaire, groupe, échéance manquée, heure marocaine, collision, déconnexion et clôture de revue |
| P2 | Montée en charge puis événements | Produit et exploitation | Paliers mesurés, budget mémoire et fréquence respectés. Décision séparée pour rapprochement, correction humaine et diffusion Africa-Chain |

### Recette de fidélité au besoin initial

**Avant le départ**

1. Retenir trois éditeurs indépendants, avec décision applicable à la veille interne et au mode d’accès. Si le trio est impossible, enregistrer la cause par fiche. Chercher des remplaçants uniquement pour les besoins manquants.
2. Choisir une période explicite contenant des notices vérifiables chez chaque éditeur. Fixer une référence de comparaison autorisée, sans copier le texte intégral. L’objectif des dix jours est une fenêtre, non une garantie de disponibilité des archives.
3. Observer la santé réelle, le temps de validité restant, l’identité et la version du lecteur. Prévisualiser exactement les trois fiches dans le portail. Contrôler une attribution et au moins une notice attendue par source.

**Pendant la campagne**

4. Lancer une fois depuis le compte administrateur. Constater une seule campagne et trois tâches distinctes. Chaque source doit passer du statut en attente au traitement puis à un état final explicite, avec nombre de lectures, rejets et couverture.
5. Vérifier dans Publications les titres, URL d’origine, langues, dates, types et attributions, ainsi que l’absence d’extraits non permis. Comparer le nombre de notices attendues à celui des notices nouvelles, modifiées et inchangées. Un lot vide correctement filtré peut être techniquement valide, mais ne valide pas le parcours de publication de cette source.
6. Distinguer « réussite technique », « données utiles » et « période entièrement couverte ». Si matched dépasse dix, annoncer les notices non retenues. Si la couverture est inconnue, le bilan le dit.

**Après livraison**

7. Rejouer dans les intervalles autorisés. Les mêmes URL inchangées ne créent aucune ligne supplémentaire. Une modification légitime met à jour la même ligne. Ne pas confondre un changement réel du flux avec un échec d’idempotence.
8. Valider la coupure et la reprise dans un banc isolé avant toute interruption volontaire de la liaison d’administration. Vérifier les cas avant livraison, après livraison et avant confirmation, révocation et preuve expirée. Aucun accès direct de repli. Ne jamais compromettre l’unique moyen d’accès distant pour une recette.
9. Clôturer manuellement et contrôler la disparition du bilan et des tâches, la conservation des seules notices et derniers états attendus. Vérifier la restauration sur une copie isolée. Documenter le verdict de recette sans constituer un historique permanent de contenus.

## 11. Conclusion pour l’arbitrage produit

La valeur déjà produite est réelle. Le poste et le serveur communiquent, les rôles sont séparés, les données structurées et les refus techniques sont testables. La principale dérive est d’avoir développé l’étude des sources et les garde-fous plus vite que la capacité à fournir des publications réelles, bilingues et renouvelables.

**Le prochain indicateur de réussite devrait être le nombre d’éditeurs distincts ayant livré au moins une notice conforme par le parcours utilisateur, avec une seconde lecture sans doublon.** Aucune preuve de ce résultat pour un trio réel n’est disponible au 1er janvier. Après sa démonstration, le jalon déterminant sera un passage marocain en français et arabe avec découverte HTML préautorisée. Cela permettra de distinguer une réussite du lecteur RSS de la réussite du produit initial.
