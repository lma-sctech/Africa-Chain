# SC-Hub · Qualification du pilote manuel

[Dernier contrôle du catalogue complet](qualification-catalogue-reel.md)

## Décision en vigueur · 31 décembre 2026

Trois sources distinctes restent obligatoires. Aucun passage individuel ni élargissement à un domaine tiers. Les sections ci-dessous conservent les observations antérieures. La [mise en service du lecteur RSS/Atom](transport-ubuntu.md) a validé la sonde réseau. Elle ne valide pas les flux des éditeurs.

| Dossier | Éléments vérifiés | Condition restante |
|---|---|---|
| [OMC](https://www.wto.org/french/res_f/webcas_f/rss_f.htm) | Flux français lu ponctuellement sur Ubuntu puis importé manuellement. Attribution « nouvelles de l’OMC ». | Confirmer le périmètre du millésime pour le prochain passage et distinguer l’usage interne du droit de collecte en campagne. |
| [OMI](https://www.imo.org/fr/about/pages/rss.aspx) | Répertoire officiel. Le contrôle Ubuntu antérieur des règles a reçu une redirection. | Obtenir un flux direct admis sans redirection et préciser l’usage collectif. |
| [IRENA](https://www.irena.org/rssfeed) | Refus HTTP 403 antérieur lors du contrôle des règles. | Garder la source bloquée tant qu’un canal admis n’est pas identifié. |
| [Logistics Management](https://www.logisticsmgmt.com/site/follow_us) | Le guide RSS indexé indique une adresse hébergée chez FeedBurner. | Identifier un flux sur le domaine de la fiche. Le lecteur refuse le changement d’origine. |

La vérification documentaire n’a pas établi deux autres flux utilisables parmi les 18 fiches. Aucun contact éditeur ni collecte supplémentaire. Les droits restent inchangés.

### Validation technique depuis Sources

Ouvrir **Sources → Qualifier**, enregistrer le format, le chemin du flux et la rubrique des articles puis rouvrir la fiche. Dans **Validation technique du flux**, sélectionner un fichier XML UTF-8 autorisé de 512 Kio maximum provenant de l’adresse affichée. Confirmer sa provenance puis valider la version. Le diagnostic local sur texte collé reste indicatif.

Le [contrôle Django](backend/hub/feed_validation.py) utilise le parseur et les règles d’ingestion du pilote. Il écarte notamment les liens hors rubrique, les langues non prévues, les formats incohérents et les XML dangereux. La fiche conserve seulement la version validée, la méthode, l’heure et le nombre de notices retenues, plafonné à dix. Aucun XML, nom de fichier ou article enregistré. Le fichier est envoyé au backend local. Sa provenance est déclarée par l’administrateur, sans vérification en ligne.

Un échec de contrôle ne remplace pas une validation antérieure. Une modification de la version de qualification ou du périmètre invalide le résultat. Une validation sur échantillon ne lève ni le blocage des droits ni celui du réseau. Le XML du passage OMC antérieur n’a pas été conservé. Aucune preuve technique n’est déduite des neuf publications déjà enregistrées.

### Recette du formulaire

Les 52 tests Django ont réussi. Le [scénario Chromium](tests/feed_browser.py) du laboratoire isolé ouvre trois fiches sans validation technique, fournit les échantillons RSS et Atom puis confirme que la bibliothèque reste vide et qu’aucune campagne n’a été créée par la validation. Les trois passages explicites suivants retrouvent les résultats de la recette initiale, y compris la relecture sans doublon. Cette vérification porte sur le formulaire et le traitement, avec réseau simulé uniquement dans le laboratoire.

## 31 décembre 2026 · Première lecture interne des nouvelles de l’OMC

L’[OMC présente son service RSS](https://www.wto.org/french/res_f/webcas_f/rss_f.htm) pour la lecture des nouvelles et demande de citer « nouvelles de l’OMC ». Le périmètre choisi est la lecture interne non commerciale. [Conditions générales de réutilisation](https://www.wto.org/english/info_e/copyrights_permissions_e.htm). Aucune diffusion vers Africa-Chain.

Une nouvelle lecture ponctuelle sur Ubuntu a obtenu HTTP 200 pour les règles puis pour le [flux français](https://www.wto.org/library/rss/latest_news_f.xml) via la passerelle, après contrôle de sortie. Le parseur a appliqué le préfixe de la fiche 5, sans ouvrir les articles. Un changement de millésime hors de /french/news_f/news26_f/ demande une nouvelle vérification. Le XML brut n’a pas été archivé.

Le [chargement manuel Django](backend/hub/management/commands/import_wto_rss.py) a vérifié l’intégrité des métadonnées transférées via SSH, la rubrique, les champs et les liens. Neuf nouvelles, neuf URL distinctes, dates du 11 au 22 décembre 2026, zéro extrait. La relecture transactionnelle du même lot a retrouvé neuf notices inchangées sans nouvel accès au site. La source reste non autorisée pour les campagnes et non planifiée. Ce passage utilise une commande d’administration, pas le bouton de lancement du portail.

## 31 décembre 2026 · Confrontation aux sources réelles

La prévisualisation manuelle des fiches 5, 8 et 15 dans le portail actif a refusé le lancement. Toutes trois sont réglées sur le français. Vérification ponctuelle séparée sur Ubuntu via la passerelle existante après verdict positif de la sonde. Aucun changement d’identité, suivi de redirection, nouvel essai après refus, téléchargement d’article ou archivage de réponse. Le script de diagnostic temporaire a été retiré.

| Fiche | Réponse observée sur Ubuntu | Conséquence |
|---|---|---|
| [OMC](https://www.wto.org/french/res_f/webcas_f/rss_f.htm) | Règles HTTP 200. Après 10 s, [flux français HTTPS](https://www.wto.org/library/rss/latest_news_f.xml) HTTP 200, text/xml, RSS, 9 entrées et 9 liens HTTPS sur le domaine. | Le parseur métier a accepté les 9 entrées en mémoire, avec le préfixe observé /french/news_f/news26_f/. Vérifier ce périmètre lors du changement d’année. |
| [OMI](https://www.imo.org/en/about/pages/rss.aspx) | [Règles](https://www.imo.org/robots.txt) HTTP 301. | Arrêt avant lecture du flux. Séparément, le lien de presse publié dans le répertoire mène à une page introuvable dans la consultation web. |
| [IRENA](https://www.irena.org/rssfeed) | [Règles](https://www.irena.org/robots.txt) HTTP 403. | Arrêt avant lecture du répertoire sur Ubuntu. La raison du refus demeure inconnue. |

Le résultat OMC précise le [rapport documentaire initial](qualification-18-sources.md). Son répertoire publie des liens HTTP mais la variante HTTPS française a répondu sur le parcours vérifié. Seule la compatibilité du parseur avec cette réponse est établie. Le préfixe de rubrique est déduit des liens observés, sans garantie de stabilité. Ni la fréquence autorisée, ni les droits de réutilisation, ni la persistance des données réelles en base n’ont été validés. Aucun des trois sites n’est activé en campagne.

## 31 décembre 2026 · Recette métier RSS 2.0 et Atom

Sur Docker Desktop, le [projet de recette](compose.feeds.yaml) a exécuté trois campagnes manuelles dans Chromium. Le [scénario](tests/feed_browser.py) couvre la connexion, la consultation des paramètres de flux, la sélection des trois fiches, la prévisualisation, la confirmation, le bilan, la lecture des publications et la clôture. Les trois fiches de laboratoire sont préqualifiées. Le contrôleur de test simule la décision réseau uniquement dans la base temporaire et fournit les XML en mémoire. L’agent v2 sans réseau lit par socket Unix. Les données transitent par Django et PostgreSQL.

| Passage | Lectures XML | Nouvelles | Modifiées | Inchangées | Total après clôture |
|---|---:|---:|---:|---:|---:|
| Initial | 3 | 6 | 0 | 0 | 6 |
| Correction du premier titre français | 3 | 0 | 1 | 5 | 6 |
| Relecture identique | 3 | 0 | 0 | 6 | 6 |

Deux flux RSS en français et anglais, un flux Atom en arabe. Chaque flux comporte trois entrées dont un doublon. Aucun téléchargement d’article, appel Qwen ou extrait conservé. Les [44 tests Django](backend/hub/test_feeds.py) de la suite complète ont réussi, dont quatre tests dédiés au traitement des flux.

Sur Ubuntu, un [contrôle séparé](tests/feed_worker.py) dans un conteneur v2 temporaire sans réseau a confirmé une lecture et deux notices par langue. Le module a été monté en lecture seule, sans remplacement de l’agent permanent. Cette recette ne valide pas le trajet Windows–Ubuntu pour une campagne de flux.

Après arrêt du banc, le portail courant mis à jour conserve les 18 fiches avec la même empreinte et 18 dossiers. Aucune source d’exécution, campagne, tâche ou publication. La [procédure de rejeu](README.md#flux-rss-et-atom) est indépendante du catalogue courant.

## 31 décembre 2026 · Vérification locale RSS et Atom

Depuis **Sources → Qualifier → Tester un flux RSS ou Atom hors ligne**, coller un court XML expurgé dont l’usage est permis. Le contrôle est indépendant des sélecteurs HTML et ne nécessite aucune rubrique enregistrée. Le bouton **Effacer le XML** vide l’échantillon et le résultat. Aucun contenu n’est envoyé à Django par cette fonction.

| Candidat documentaire | Élément vérifiable | Point encore ouvert |
|---|---|---|
| OMC | Les répertoires [FR](https://www.wto.org/french/res_f/webcas_f/rss_f.htm) et [EN](https://www.wto.org/english/res_e/webcas_e/rss_e.htm) indiquent respectivement `latest_news_f.xml` et `latest_news_e.xml` en HTTP. | Obtenir une référence HTTPS officielle. Ne pas convertir automatiquement les adresses. |
| OMI | Le [répertoire](https://www.imo.org/en/about/pages/rss.aspx) distingue presse, réunions et podcasts. | Confirmer l’URL XML de la presse et les langues des entrées. |
| IRENA | [Répertoire indexé](https://www.irena.org/rssfeed), rubrique Latest News. | Ouverture documentaire non aboutie. Confirmer le point d’accès actuel et les langues. |

Ces candidats n’altèrent pas le trio de la prévisualisation. Les [droits et fréquences](qualification-18-sources.md) restent à confirmer pour chacun.

Le diagnostic examine les entrées RSS 2.0 et Atom, pas la conformité complète aux normes. Il recherche un titre court, une date RSS ou ISO, une langue FR, AR ou EN déclarée et un lien absolu HTTPS simple de même origine. Il déduplique les chemins conformes. Il refuse notamment les paramètres, liens externes et DTD. Une entrée écartée peut être valide au sens du standard mais incompatible avec le pilote. Les formats de date acceptés sont ceux du navigateur après contrôle de la forme et du calendrier.

Pour rejouer les cas synthétiques dans Chromium sur le portail local, utiliser `docker compose run --rm --no-deps tools python tests/browser.py --feeds`. Les domaines correspondent aux fiches existantes. Les titres, chemins, langues et dates de test ne décrivent pas les flux réels. Le contrôle ne certifie ni les droits, ni le transport réseau, ni la compatibilité du collecteur Ubuntu.

**Arrêt au contrôle préalable.** Le portail déployé a examiné les 18 fiches. Zéro remplacement admissible et zéro fiche admissible sur les trois priorités. La sélection manuelle représente au plus 30 pages. Aucune tâche, requête de collecte, publication ou règle créée.

| Étape | Résultat du 30 décembre 2026 |
|---|---|
| Sauvegarde | Configuration et archive PostgreSQL locales dans `backup.local/pilot-20261230175705`, hors Git. Restauration des tables métier après migration vérifiée séparément avec 18 fiches. |
| Séparation | Portail débarrassé d’Atlas, inscription des profils fictifs refusée. Tests isolés sur base éphémère. L’image historique reste disponible pour le retour arrière. Le lanceur actif utilise la v2. |
| Django | Migration 0005 appliquée. Registre Site lié à Source pour les tâches et publications, périmètre figé sur Job. Contrôle par POST `/api/v1/campaigns/preview`, confirmation par identifiants et révisions. Contrat OpenAPI et types régénérés. |
| Recette | 36 tests Django et 8 tests de liaison réussis. Cycle catalogue testé en base temporaire avec décision réseau simulée. Scrapy isolé a traité 6 pages Atlas. Chromium a contrôlé la sélection, le refus, le formulaire hors ligne et les filtres sur liste vide. |
| Confidentialité | Liaison active et collecteur isolé. DNS et trajet de collecte non qualifiés. Dernier changement du mot de passe Ubuntu daté du 17 décembre, rotation privée après divulgation à confirmer. |
| Blocage technique | La politique réseau reste fermée. Aucune validation distante ne produit encore la version certifiée du plan. Django reçoit les signaux v2. Le service de transport de pages n’est ni installé ni qualifié. Le formulaire hors ligne ne peut pas lever ces blocages. |

Pour revenir à la configuration précédente, arrêter les services applicatifs hors campagne, restaurer la sauvegarde dans une base distincte, vérifier les décomptes et reconstruire les images depuis la copie précédente avant bascule. Conserver la base courante intacte. Le retour arrière complet n’a pas été exécuté.

Les 18 fiches ont été examinées le 30 décembre 2026. Aucune décision de droits ni aucun plan validé ne figure dans la base. Les références ci-dessous proviennent d’une recherche documentaire sur les pages publiques indexées. Aucun site du catalogue n’a fait l’objet d’une collecte SC-Hub. Une URL de rubrique ou de documentation ne constitue pas une autorisation.

## Contrôle de l’agent v2 sur Ubuntu

Le 30 décembre 2026 à 18 h 25 UTC, le portail a confirmé l’agent v2 connecté et isolé après reconnexion du tunnel. Les 37 tests Django ont réussi. Les cinq tests de l’image ont réussi sur Windows puis Ubuntu avec des fragments en mémoire et un relais simulé. L’inférence Qwen sur le conteneur actif a correctement classé deux jeux de compteurs. Le modèle intervient seulement dans le choix parmi des plans déjà validés et ne peut pas ouvrir de domaine.

La collecte utilise une interface de lecture locale limitée au jeton et au chemin de la tâche. Aucun lecteur externe n’est monté. L’agent traite des fragments avec les sélecteurs Scrapy, sans téléchargement direct. La réception de lots réels, la résolution DNS et le trajet de collecte restent à valider de bout en bout. Les 18 fiches restent inchangées.

## Transport v2 en recette isolée

Le [lecteur](runner/reader.py) dessert une liste finie de chemins par tâche via un socket Unix. Il contrôle le jeton, le périmètre de la rubrique, les doublons, le délai commun par hôte, la taille, le budget, la révocation et l’expiration. Il exige un fournisseur de pages. Seuls des fournisseurs de recette sont branchés.

| Environnement | Résultat | Limite |
|---|---|---|
| Docker local sans réseau | 5 tests réussis, trois hôtes fictifs, neuf pages, six articles FR/AR | Serveur HTTP de boucle locale et classement déterministe |
| Docker Ubuntu sans réseau | 5 tests réussis en 38,9 secondes avec Qwen local et les mêmes pages | Qwen reçoit les compteurs, aucun accès à la base du portail |
| Django et agent v2 en conteneurs séparés | Deux passages de neuf pages. Six créations puis six fiches inchangées. Double confirmation sans tâche supplémentaire, clôture vérifiée | PostgreSQL temporaire, autorisation et classement simulés dans la recette uniquement |

Le contrôle en base courante après arrêt du banc retrouve 18 fiches, zéro publication et zéro tâche. Le transport courant reste indisponible. Le test ne qualifie pas le DNS, la sortie HTTPS, les redirections réelles ou les droits de collecte des sites. Le refus HTTP 302 est testé dans le fournisseur local uniquement.

### Rejouer depuis Sc-hub

```powershell
docker run --rm --network none --read-only --cap-drop ALL --security-opt no-new-privileges --tmpfs /tmp -v "${PWD}/runner/reader.py:/app/reader.py:ro" -v "${PWD}/tests/transport_v2.py:/app/transport_v2.py:ro" sc-hub-runner:catalogue-v2 python -B transport_v2.py
docker compose -f compose.transport.yaml up --build --exit-code-from integration
docker compose -f compose.transport.yaml down
```

Le second test utilise le projet Docker distinct `sc-hub-transport-test`, sans port publié. La base PostgreSQL et les sockets sont en mémoire. Le [contrôleur de recette](tests/transport_api.py) est réservé à ce projet.

## Sélection prioritaire

| Source | Piste à examiner | Décision de préparation |
|---|---|---|
| IRENA | [Flux RSS officiels](https://www.irena.org/rssfeed) · [Conditions](https://www.irena.org/terms-and-conditions) | Vérifier les métadonnées des actualités et les conditions propres à chaque publication. Aucun extrait. |
| SteelOrbis | [FAQ](https://www.steelorbis.com/support/frequently-asked-questions.htm) · [Contrat](https://www.steelorbis.com/support/membership-contract.htm) | Accès et stockage soumis à restrictions. Exclure du tirage tant que le périmètre contractuel est inconnu. Aucun compte ni contenu réservé. |
| OMC | [Flux RSS officiels](https://www.wto.org/english/res_e/webcas_e/rss_e.htm) · [Droits](https://www.wto.org/english/info_e/copyrights_permissions_e.htm) | Distinguer actualités, documents officiels et publications. Vérifier la langue et les usages avant toute intégration. |

## Autres fiches

| Source | Référence ou rubrique candidate | Point à vérifier |
|---|---|---|
| World Steel Association | [Conditions](https://worldsteel.org/global/terms-of-use/) | Communiqués et réutilisation des statistiques séparément |
| Fastmarkets | [Conditions](https://www.fastmarkets.com/terms-of-use/) | Périmètre de licence et contenus payants |
| ITC | [Portail utilisateur](https://users.intracen.org/terms-of-use) | Confirmer les dispositions du site éditorial, distinct du compte |
| OMD | [Site institutionnel](https://www.wcoomd.org/) | Rubrique publique et droits à identifier |
| OMI | [Conditions du site](https://www.imo.org/fr/about/pages/imo-website-terms-and-conditions-of-use.aspx) | Limites applicables aux actualités françaises |
| UNCTAD | [Transport et logistique](https://unctad.org/topic/transport-and-trade-logistics) · [Droits](https://unctad.org/copyright) | Seule entrée déjà thématique. Restreindre le périmètre aux actualités autorisées |
| BIMCO | [Conditions](https://www.bimco.org/web/terms-conditions/) | Séparer annonces publiques et contenus membres |
| ANP | [Site institutionnel](https://www.anp.org.ma/) | Vérifier l’éligibilité institutionnelle et les rubriques FR/AR |
| Tanger Med | [Conditions](https://www.tangermed.ma/fr/conditions-utilisation/) | Vérifier la création de liens et la réutilisation |
| Marsa Maroc | [Conditions](https://www.marsamaroc.co.ma/en/terms-use) | Délimiter les communiqués et les champs permis |
| AIE | [Demandes de droits](https://www.iea.org/terms/rights-requests) | Distinguer actualités et jeux de données |
| Supply Chain Digital | [Conditions](https://supplychaindigital.com/user-agreement) | Licence éditoriale et automatisation |
| Logistics Management | [Contact éditeur](https://www.logisticsmgmt.com/site/contact_us) | Identifier les conditions applicables à la rubrique |
| CSCMP | [Site principal](https://cscmp.org/) | Identifier les actualités publiques, exclure les espaces membres |
| TRAINS | [Restrictions](https://trainsonline.unctad.org/disclaimer) | Base de données à écarter du pilote éditorial sans périmètre spécifique |

## Règles de décision

- Les 18 fiches indiquent actuellement FR, un délai de 10 secondes et aucun extrait. Ce sont les valeurs du catalogue. Langue, fréquence, accès automatisé et stockage doivent être vérifiés par rubrique.
- Les deux pages RSS sont des répertoires à examiner. Le simulateur actuel lit des fragments HTML. Il ne valide pas un flux RSS ou Atom.
- Le tirage ne retient que des fiches admissibles. Les trois priorités passent avant les autres. Avec moins de trois fiches admissibles, aucune campagne ne démarre.
- Le plafond du pilote est de 10 pages par fiche, découverte comprise, avec une limite plus basse si la fiche le prévoit. Les plafonds enregistrés de 50 pages sont conservés.
