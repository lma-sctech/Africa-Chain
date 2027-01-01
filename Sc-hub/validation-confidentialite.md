# Recette de confidentialité SC-Hub

## 31 décembre 2026 · Lecteur de recette installé sur Ubuntu

**Résultat limité au banc.** Après authentification sudo interactive, inspection directe des conteneurs. Le collecteur actif utilise le réseau `none`, une racine en lecture seule et l’UID 65532. Le relais et la passerelle partagent le réseau interne `tor-app`. Ce contrôle complète le diagnostic initial ci-dessous.

Le [lanceur](infra/ubuntu/reader-check.sh), le [lecteur](runner/reader.py), le [contrôle de liaison](tests/reader_check.py) et les [tests TLS](tests/feed_tls.py) sont installés sous `/opt/sc-hub-reader-check-v2`. Empreintes comparées avec le dépôt. Rejeu ponctuel depuis Ubuntu avec `sudo bash /opt/sc-hub-reader-check-v2/reader-check.sh`. Cette commande contacte le service de contrôle du projet Tor une fois sur le parcours nominal. Elle nécessite l’image locale catalogue-v2, la passerelle existante, nsenter et tcpdump.

| Essai sur Ubuntu | Observation |
|---|---|
| TLS local sans réseau | 5 tests réussis, dont 3 réponses XML synthétiques et les refus de certificat, de redirection et de contenu HTML |
| Liaison nominale | Client v2 sans réseau → socket Unix temporaire → lecteur de test → passerelle → sonde HTTPS fixe. Verdict positif, aucune adresse retournée au client |
| Échec de résolution injecté dans le lecteur | Lecture refusée et autorisation éphémère révoquée |
| Déconnexion Docker du seul lecteur de test | Zéro réseau attaché, lecture refusée et autorisation révoquée. Passerelle partagée maintenue en ligne |
| Observation DNS | Compteurs de capture, de filtrage et de pertes nuls sur les ports 53 et 853 dans le seul espace réseau du lecteur. Adresse de la passerelle fournie par Docker via une entrée statique. Aucun fichier de capture conservé |

Le banc s’arrête à la fin de la commande et supprime son volume temporaire. Le lanceur actif reste inchangé. Après essai, le portail retrouve 18 fiches, aucune source d’exécution, tâche, campagne, publication ou règle. Le transport courant et la collecte restent fermés.

**Limites.** La panne DNS est simulée. La coupure réseau est réelle côté lecteur uniquement. La mesure ne démontre ni le trajet DNS au-delà de la passerelle ni l’absence de tout autre protocole de résolution. La sonde indépendante ne valide pas les flux des éditeurs. Avant ouverture, il reste à qualifier la résolution sur une cible de recette contrôlée de bout en bout, les droits et quotas par flux, le traitement XML métier et le renouvellement des autorisations. Ne pas brancher le banc de diagnostic sur les campagnes.

## 31 décembre 2026 · Diagnostic Ubuntu et transport TLS isolé

**Décision — maintenir la collecte fermée.** SSH répond. Le portail constate une liaison active, un agent v2 isolé et aucun lecteur de catalogue disponible. La commande de contrôle Docker sur Ubuntu a demandé une authentification sudo interactive. L’état d’isolation repose ici sur la télémétrie de l’agent, sans inspection indépendante du conteneur distant.

Le contrôle Infrastructure du 31 décembre à 03 h 03 min 20 s UTC a obtenu un nouveau verdict positif de la sonde HTTPS via la passerelle. Le [test Chromium](tests/browser.py) exige désormais un horodatage renouvelé après la demande et contrôle le maintien du blocage. La [sonde](runner/private_link.py) contacte uniquement le service du projet Tor avec un agent utilisateur logiciel fixe. Ce service voit l’adresse de sortie. Le verdict conserve un booléen, sans adresse. Sa validité est temporaire. Il ne couvre ni le DNS métier ni une requête vers un éditeur.

Sur Docker Desktop, le [banc TLS](tests/feed_tls.py) utilise le lecteur v2, une socket Unix et une origine HTTPS sur boucle locale, avec une paire de clés temporaire. Les trois réponses XML synthétiques FR, AR et EN sont transmises octet pour octet. L’origine reçoit uniquement les en-têtes Host et Accept-Encoding. Les quatre autres cas refusent une autorité non approuvée, une identité de certificat incorrecte, un 302 et une réponse HTML. Aucun téléchargement externe. Aucun parsing métier du XML par le collecteur.

Les cinq tests préexistants de [transport v2](tests/transport_v2.py) réussissent également, dont trois sites fictifs, neuf pages HTML et six articles en mémoire, sans Qwen. Après ces contrôles, 18 fiches et zéro tâche, campagne, règle, publication ou source d’exécution dans la base active.

### Rejouer depuis Sc-hub

```powershell
docker run --rm --network none --read-only --cap-drop ALL --security-opt no-new-privileges --tmpfs /tmp -v "${PWD}/runner/reader.py:/app/reader.py:ro" -v "${PWD}/tests/feed_tls.py:/app/feed_tls.py:ro" sc-hub-runner:catalogue-v2 python -B feed_tls.py
docker run --rm --network none --read-only --cap-drop ALL --security-opt no-new-privileges --tmpfs /tmp -v "${PWD}/runner/reader.py:/app/reader.py:ro" -v "${PWD}/tests/transport_v2.py:/app/transport_v2.py:ro" sc-hub-runner:catalogue-v2 python -B transport_v2.py
```

Seule la commande suivante sollicite la sonde externe via le portail. Attendre au moins 30 secondes après le dernier contrôle.

```powershell
docker compose run --rm --no-deps tools python tests/browser.py --infra --verify-privacy
```

Avant un essai éditeur, qualifier le lecteur dédié sur Ubuntu, observer le trajet DNS et TLS sur une destination de contrôle, vérifier le refus en cas de coupure et finaliser les [conditions par source](qualification-18-sources.md). L’[OMC](https://www.wto.org/english/info_e/copyrights_permissions_e.htm) distingue les usages commerciaux, l’[OMI](https://www.imo.org/en/about/pages/imo-website-terms-and-conditions-of-use.aspx) encadre l’usage personnel et les [conditions IRENA](https://www.irena.org/terms-and-conditions) restent à confirmer pour la veille collective. Aucun quota de collecte convenu pour ces flux.

## Recette du lot 4 bis — 30 décembre 2026

**Verdict.** Pilote Atlas opérationnel et accès aux sources externes bloqué. Les 18 fiches sont toujours présentes. Aucune des 18 URL n’a servi de cible de test.

| Repère | Résultat | Preuve et limites |
|---|---|---|
| T01 et T04 | Réussis | Docker signale le mode none, UID 65532 et racine en lecture seule. Seule la boucle locale existe. Les tests de sélection de route IPv4 et IPv6 vers des adresses de documentation échouent sans envoyer de paquet |
| T02 | Partiel | La sonde TLS a reçu le verdict positif du service du projet Tor avant et après interruption. Aucun relevé indépendant de l’IP domestique et aucune comparaison directe |
| T03 | Non qualifié | Scrapy n’a pas de route externe. Le trajet DNS complet d’une collecte réelle n’a pas été mesuré |
| T05 et T06 | Partiels | Arrêt du relais de diagnostic uniquement. Le portail signale un échec et garde la collecte bloquée. Sonde positive après reprise. La passerelle partagée a été laissée en service |
| T07 et T08 | Partiels | Arrêt et relance du tunnel, invalidation de l’ancien résultat, recréation des services Compose et reconnexion. Le moteur Docker de l’hôte entier n’a pas été redémarré |
| T09 et T10 | Réussis dans le périmètre actuel | Refus des chemins internes non prévus et d’une URL absolue par le relais. Test simulé d’une redirection HTTP refusée par la sonde |
| T11 et T12 | Partiels | Tests de non-conservation de champs témoins, contrôle des sorties de journalisation et recherche de marqueurs sensibles dans les extraits récents. Aucun marqueur détecté. Couverture limitée aux échantillons contrôlés |
| T13 | Réussi | Sélection externe et échéance interdite refusées dans les tests Django |
| T14 | Réussi | Deux passages après déploiement, six pages par passage, quatre publications distinctes, deux par langue. Clôture réussie |
| T15 | Réussi | Inférence de contrôle avec Qwen via le relais local. Réponse non vide et arrêt du chargement demandé. Pas de découverte sur des sites tiers |
| T16 | Réussi | Administration SSH préservée, six services du poste actifs, connexion Chromium et commande depuis Infrastructure |
| T17 | En attente | Les redémarrages physiques sont réservés à l’utilisateur |
| T18 | Réussi localement | 19 tests Django, 8 tests du tunnel et des relais, build Next.js, TypeScript, OpenAPI et test Chromium. CI distante non exécutée |

## Nouvelle exécution du 30 décembre 2026, 16 h 39 à 16 h 42 UTC

| Contrôle | Résultat |
|---|---|
| Tests Docker | 26 tests Django et 8 tests des relais et du tunnel réussis |
| Chromium | Connexion, simulation fictive, sélection hors ligne des 18 fiches réparties en 8 groupes, plafond théorique de 900 pages |
| Diagnostic HTTPS | Positif à 16 h 39 min 52 s puis à 16 h 41 min 32 s UTC. Ces verdicts temporaires ne concernent que la sonde |
| Tunnel applicatif | Après 39 s de coupure, agent hors ligne, aucune mesure d’isolation affichée. Après reprise, agent connecté et ancien diagnostic invalidé. Collecte refusée dans les deux états |
| Restauration sans réseau | 2 profils, 4 publications, 0 règle et 18 fiches. Contrôle des décomptes et absence de tables de campagne et de tâches dans la copie |
| Atlas avant et après coupure | Deux campagnes clôturées, chacune avec 6 pages, 4 publications inchangées, aucune création |

**Arrêt avant le pilote externe.** Le trajet DNS de collecte reste non qualifié. Dans [privacy.py](backend/hub/privacy.py), la politique de sortie et la collecte externe restent désactivées même après un diagnostic positif. Dans [qualification.py](backend/hub/qualification.py), les contrôles de confidentialité et de qualification restent bloquants pour toutes les fiches actives. Les 18 fiches sont sans décision de droits et 17 pointent vers une racine sans rubrique. Aucun site du catalogue n’a été contacté. T17 reste en attente.

## Reprise du diagnostic et contrôle des échantillons

Quatre régressions reproduites puis corrigées sur l’API locale. Le diagnostic précédent est invalidé après expiration du signal agent (30 s), expiration du superviseur (35 s), absence de signal d’isolation dans une demande de travail ou lancement d’une nouvelle sonde qui reste sans réponse. Le blocage externe reste actif. Les tests simulent les délais en base temporaire.

Après correction, 33 tests Django et 8 tests de liaison réussissent. Après déploiement, le simulateur accepte 36 articles fictifs et refuse les 18 dérives prévues sans modifier le catalogue.

Pour T11 et T12, exécuter depuis `Sc-hub` la commande `powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File tests/check-sample-logs.ps1`. Le contrôle utilise un marqueur aléatoire sur deux fragments fictifs, avec une date valide puis invalide. Aucun marqueur retrouvé dans les réponses, les huit tables métier ou les journaux Compose récents des six services locaux. Cette vérification ciblée ne couvre ni les journaux Ubuntu ni les sauvegardes ni les requêtes vers des sites tiers.

## T17 — Contrôle après redémarrage des deux machines

Le 30 décembre 2026, Windows et Ubuntu ont indiqué un nouveau démarrage. Avant mise à jour du portail, les six services Compose étaient actifs, SSH fonctionnait, le tunnel était connecté et l’agent isolé. L’ouverture automatique du navigateur à la connexion Windows reste à observer.

Les deux profils Atlas et leurs quatre publications ont été retirés de la base active en conservant les 18 fiches. Les anciennes commandes de recette Atlas nécessitent désormais un environnement de test distinct avec ses propres données.

Parcours Chromium après connexion au portail, sélection aléatoire de SteelOrbis, IRENA et OMC. Plafond de 150 pages, lancement bloqué, zéro requête de collecte à 5, 10 et 15 secondes. Contrôle final en base sans campagne, tâche ou règle. La reprise de la liaison est confirmée. Aucune collecte réelle n’a été exécutée.

## Relevés complémentaires

Le réseau utilisé par le moniteur existant est conforme à son manifeste actuel. Il est déclaré interne. Ce constat explique le rattachement observé, sans qualifier à lui seul le moniteur. Les neuf conteneurs initiaux ont été inventoriés. Deux relais ont été ajoutés. Le routage des huit autres services n’a pas été modifié. L’audit ne couvre pas chaque flux historique ou futur du serveur.

Les secrets de signature Django, de liaison de l’agent et de PostgreSQL ont été renouvelés. Le mot de passe du portail reste inchangé. Le mot de passe système Ubuntu doit être changé par saisie privée. La restauration isolée retrouve deux profils Atlas, quatre publications, zéro règle et 18 fiches de catalogue. Ce contrôle porte sur les décomptes.

## Rejouer la recette

Depuis Sc-hub avec Docker Desktop actif, hors campagne et sans planification active.

```powershell
docker compose -f compose.atlas.yaml run --build --rm tests
docker compose -f compose.atlas.yaml down
docker compose run --rm tools python -m unittest discover -s tests -p 'test_*.py'
docker compose run --rm tools python tests/browser.py --infra
docker compose -f compose.feeds.yaml up --build --exit-code-from browser
docker compose -f compose.feeds.yaml down
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File infra/restore.ps1
```

La commande navigateur accepte en plus `--verify-privacy` pour demander volontairement la sonde externe. Vérifier ensuite le verdict dans Infrastructure. La commande de contrôle de l’agent Ubuntu est `sudo docker exec -i sc-hub-runner python -u - < isolation.py` depuis le répertoire de préparation après transfert du test. Elle lance une inférence locale. Ne pas l’exécuter pendant une autre tâche lourde.

Les tests sur le poste et le serveur ne constituent pas une certification d’anonymat.
