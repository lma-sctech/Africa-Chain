# SC-Hub · Valeurs codées en dur et données fictives

> État historique avant nettoyage. Voir le [bilan des corrections et les problèmes restants](problemes-produit.md) pour l’état actuel.

Audit du 31 décembre 2026. Lecture des sources du dépôt, de la base PostgreSQL du portail Docker et de l’état remonté par l’agent. Aucun test injectant des données, aucune requête vers les éditeurs. L’installation Ubuntu n’a pas été comparée fichier par fichier au dépôt. Les sauvegardes et secrets locaux sont hors périmètre.

## 1. Ce qui est réellement enregistré

| Objet | Constat | Interprétation |
|---|---|---|
| Catalogue | 18 fiches actives, 8 groupes, aucune archive. Aucun nom ou domaine de démonstration identifié. | 18 inscriptions ne signifient pas 18 collecteurs actifs. |
| Paramètres | 18 sur 18 en français seul, actualités, priorité normale, 50 pages, délai de 10 s, sans extrait. | Valeurs enregistrées identiques aux défauts du formulaire. Elles ne prouvent ni les langues disponibles ni les limites de chaque éditeur. |
| Recherche documentaire | 18 fiches en attente, 14 « Non testée » et 4 « Incompatible ». 18 questions distinctes mais seulement 2 formulations de limites. | Les quatre incompatibilités enregistrées concernent SteelOrbis, Fastmarkets, Tanger Med et TRAINS. Ce classement documentaire peut vieillir. |
| Qualification opérationnelle | 17 fiches vides et une fiche OMC renseignée. Une seule ligne dans `hub_source`, clé `s5`, statut « Lecture RSS manuelle », autorisation et qualification à faux. | L’import manuel et la collecte automatique sont séparés. |
| Publications | 9 URL distinctes sous `www.wto.org/french/news_f/news26_f/`, sans extrait. | Aucune publication Atlas identifiée. Contrôle des enregistrements, sans nouvelle vérification auprès de l’éditeur. |
| Activité | 0 campagne, 0 tâche et 0 programmation. | Les 9 publications ne constituent pas une campagne multisite. |

## 2. Priorité haute · Écarts qui influencent les décisions

| Emplacement | Valeur ou logique fixe | Conséquence |
|---|---|---|
| [Confidentialité, lignes 28–55](backend/hub/privacy.py#L28) et [pilote](backend/hub/pilot.py#L13) | `dns_verified=None`, `outbound_policy_active=False` et `collection_allowed=False`. Le pilote exige les trois à vrai. | Une sonde réussie seule ne peut jamais ouvrir la collecte. Au relevé, agent v2 isolé, transport catalogue indisponible et aucune vérification de passerelle récente. Conserver le blocage tant que les contrôles manquent. |
| [Confidentialité, lignes 49–52](backend/hub/privacy.py#L49) | `direct_access_blocked` et `collector_isolated` dérivent du même signal. | Deux indicateurs affichés pour une seule observation. Ils ne démontrent pas indépendamment l’absence de fuite. |
| [En-tête](frontend/app/page.tsx#L189), [qualification](frontend/app/qualification.tsx#L77), [infrastructure](frontend/app/infrastructure.tsx#L96) | « Collecte externe bloquée » écrit en dur à trois endroits. | Conforme au verrou actuel. Le texte resterait affiché si la politique changeait. Le motif détaillé d’infrastructure est dynamique. |
| [Supervision Django](backend/hub/monitor.py#L59) et [panneau](frontend/app/infrastructure.tsx#L70) | `database=True` après lecture en base et Django « Disponible » après réponse de l’API. « Serveur connecté » dépend du dernier signal de l’agent. | Indices de fonctionnement indirects. L’agent est considéré actif pendant 30 s, les autres relevés pendant 35 s. Aucune de ces mentions ne garantit que toute la chaîne fonctionne. |
| [Modèle Source](backend/hub/models.py#L9) et [import OMC](backend/hub/management/commands/import_wto_rss.py#L68) | Les seuls choix Django de `Source.key` sont encore `fr` et `ar`, libellés Atlas FR et Atlas AR. L’import écrit `s{site.pk}`. | La clé réelle `s5` existe en base mais échouerait à la validation Django du champ. C’est un reliquat Atlas dans le modèle courant. |
| [Test navigateur](tests/browser.py#L16), [création Atlas QA](tests/browser.py#L215), [test API](tests/check.py#L13) | Les scripts ciblent directement le port courant 3170. Selon les options ils tentent de créer puis archiver une fiche Atlas QA, d’enregistrer des sources, de programmer ou de lancer une campagne. | Risque de réintroduire des données de test si les opérations aboutissent. Aucun de ces scénarios n’a été lancé pendant l’audit. Vérifier la cible avant toute écriture de test. |

## 3. Portail · Ce que l’utilisateur peut prendre pour une donnée

| Vue | Constat |
|---|---|
| [Publications, lignes 7 et 112](frontend/app/library.tsx#L7) | Une illustration SVG de bateau et grues accompagne tous les articles. Elle est décorative et ne vient d’aucun flux. |
| [Publications, lignes 28–30](frontend/app/library.tsx#L28) | Favoris, lus et sélection démarrent dans des ensembles vides en mémoire React. Les articles peuvent tous réapparaître non lus après rechargement. Aucun historique de lecture persistant derrière ce compteur. |
| [Attribution](frontend/app/library.tsx#L15) | Le préfixe `https://www.wto.org/french/news_f/` déclenche « nouvelles de l’OMC ». Les autres URL utilisent le nom de source. Conserver cette attribution lors d’une généralisation. |
| [Sources](frontend/app/catalogue.tsx#L28) | Groupe initial Maroc, FR, actualités, priorité normale, 50 pages, 10 s et aucun extrait. `www.exemple.ma` est une indication de saisie. Le filtre de langue tient aussi compte de la recherche documentaire, alors que la ligne affiche la configuration. |
| [Recherche](frontend/app/research.tsx) et [qualification](frontend/app/qualification.tsx) | Listes de langues, droits, états de canaux et priorités prédéfinies. Valeurs de départ FR et « À confirmer ». Les exemples de chemins de flux sont des aides à la saisie. |
| [Accueil et connexion](frontend/app/page.tsx#L141) | Identifiant `admin` prérempli, libellés Maroc et lecture interne fixes. Les compteurs du catalogue, des publications et des programmations viennent des données. Un compteur de droits renseignés ne mesure pas l’admissibilité complète. |
| [Prévisualisation](frontend/app/catalogue-preview.tsx#L124) | Les trois organismes prioritaires et le plafond de 10 pages sont repris côté interface. « 0 requête envoyée » décrit la prévisualisation, sans compteur réseau. |
| [Infrastructure](frontend/app/infrastructure.tsx#L63) et [mesures](runner/metrics.py#L19) | Nom « SC-Hub Server » fixe. Actualisation de l’écran toutes les 5 s, 60 points en mémoire, cache de mesures de 10 s. Des points peuvent se répéter. CPU, mémoire et disque utilisent la télémétrie. Le disque correspond à la racine visible par l’agent. La présence du module Scrapy ne prouve pas qu’une tâche tourne. Débit indiqué non mesuré. |
| [Tableau de bord](backend/hub/api.py#L92) et [bibliothèque](frontend/app/library.tsx) | Récupération globale toutes les 4 s, pagination locale 25/50/100 et fenêtres 1/7/30/90 jours. Le volume transféré augmente avec la base même si 25 lignes sont affichées. |
| [Agenda](frontend/app/ui.tsx) | Semaine de 7 jours, heure de Casablanca, messages du pilote prédéfinis. Les dates sont calculées. Aucune programmation fictive en base. |

## 4. Règles métier et dépendances techniques fixes

- **Pilote** — [pilot.py](backend/hub/pilot.py#L10) privilégie IRENA, SteelOrbis et l’OMC puis complète aléatoirement parmi les sources admissibles. Prévisualisation de 1 à 3 fiches, 3 requises pour être prêt, 10 pages maximum par source malgré les 50 configurées. Ces choix reprennent la consigne du premier essai.
- **OMC** — [import_wto_rss.py](backend/hub/management/commands/import_wto_rss.py#L17) accepte un import manuel sur entrée standard pour `www.wto.org`, `/library/rss/latest_news_f.xml`, FR, actualités sans extrait, articles sous `/french/news_f/`. Le périmètre enregistré en base est plus étroit, `/french/news_f/news26_f/`. Vérifier le changement d’année avant la prochaine lecture. Cette restriction annuelle est en base.
- **Documentation** — [import_research.py](backend/hub/management/commands/import_research.py) attend 18 fiches. [research_data.json](backend/hub/research_data.json#L367) contient les propositions éditoriales initiales et mentionne encore « HTTPS non vérifié » pour l’OMC. Cette note doit être rapprochée de la preuve de lecture disponible. La présence d’articles importés ne vérifie pas à elle seule le transport.
- **Validation** — [qualification.py](backend/hub/qualification.py) contient les exclusions de domaines dont `gov.ma` et `europa.eu`. [feeds.py](backend/hub/feeds.py) impose notamment 512 Kio, 500 entrées examinées et 10 résultats maximum. [Le diagnostic local](frontend/app/feed-check.tsx) limite la saisie à 60 000 caractères et 3 000 nœuds. Les deux parcours peuvent donc diverger.
- **Planification** — [planning.py](backend/hub/planning.py), [services.py](backend/hub/services.py) et [config.py](backend/config.py) définissent Casablanca, les modes ponctuel, quotidien et hebdomadaire, une tolérance de 30 s, un bail de 45 s et une revue de 15 min. Les anciennes sélections Atlas restent dans le service.
- **Agent Ubuntu** — [agent_v2.py](runner/agent_v2.py), [private_link.py](runner/private_link.py) et [metrics.py](runner/metrics.py) fixent le socket `/catalogue/reader.sock`, le modèle `qwen3.5:4b`, les ports 11434 et 18725, `tor-gateway:8118`, la sonde `check.torproject.org/api/ip` et l’identifiant de diagnostic. Les destinations restreintes servent aussi de garde-fous.
- **Installation** — [enrôlement](infra/enroll.py), [tunnel](infra/tunnel.py#L132), [installation Ubuntu](infra/ubuntu/setup.sh), [démarrage](infra/start.ps1) et [Compose](compose.yaml) dépendent du compte et du répertoire personnel Ubuntu, de l’ancienne adresse LAN, d’alias SSH, de chemins de clés, de `/opt/sc-hub-runner` et du port local 3170. L’adresse LAN utilisée comme `HostKeyAlias` identifie la clé attendue et ne prouve pas un passage par le LAN.

## 5. Où le fictif subsiste

| Emplacement | Contenu et portée |
|---|---|
| `design.local/SC-Hub.html`, vers les lignes 150 et 267–350 | Maquette locale ignorée par Git, 10 000 publications générées, date de référence du 30 décembre 2026, favoris, agenda et mesures simulés. Aucun chargement de ce jeu trouvé dans Next.js. |
| [Ancien agent](runner/agent.py#L38), [Dockerfile historique](runner/Dockerfile), [services](backend/hub/services.py#L14) | Sources Atlas FR/AR, trois pages, deux articles par profil, titres et dates préparés, domaines `.example.invalid`. La [construction v2](runner/Dockerfile.v2) utilise un autre agent. |
| [Lanceur Ubuntu](infra/ubuntu/launch.sh), activation v2 (script historique archivé hors dépôt), [liaisons](infra/ubuntu/links.sh) | Le lanceur initial référence encore l’image `pilot` avant adaptation par le script v2. Le relais utilise aussi cette image pour exécuter un autre programme. Ce nom seul ne démontre pas une collecte Atlas. |
| [Django](backend/config.py#L3) et [API](backend/hub/api.py#L92) | `ATLAS_TESTS=False` vérifié à l’exécution. L’API masque les anciens profils et ne renvoie que les publications rattachées à une fiche réelle en mode courant. |
| [Atlas](compose.atlas.yaml), [transport](compose.transport.yaml), [flux](compose.feeds.yaml), [laboratoire RSS](tests/feed_lab.py) et [simulation de transport](tests/transport_api.py) | Jeux synthétiques, domaines invalides, réponses Qwen et états réseau simulés, identifiants réservés aux essais. À distinguer des scripts qui visent directement le port 3170. |

## 6. Ordre conseillé pour le nettoyage

1. Empêcher les tests d’écriture de viser le portail courant et sortir les choix Atlas du modèle de production en préservant les clés existantes.
2. Distinguer dans l’interface l’état mesuré, l’état déduit, l’absence de mesure et le verrou de politique. Maintenir les protections réseau.
3. Corriger la présentation des lus, favoris et illustrations. Centraliser l’attribution par source et vérifier la portée annuelle OMC.
4. Revoir les 18 configurations individuellement avant de les employer pour une campagne. Séparer les règles du premier pilote des paramètres généraux.
5. Paginer les publications côté API et rendre explicite la fraîcheur de chaque échantillon d’infrastructure.

Aucune suppression en base n’est justifiée par ces résultats. Ce relevé cible les constantes qui affectent les données, les décisions et l’exploitation. Il exclut les constantes purement graphiques et les valeurs secrètes.
