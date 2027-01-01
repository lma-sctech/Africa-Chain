# SC-Hub · Inventaire de nettoyage du 1er janvier 2027

[Audit de collecte](audit-collecte-2027-01-01.md) · Inventaire antérieur au nettoyage. Voir le [bilan des opérations](nettoyage-2027-01-01.md). Chemins locaux relatifs à Sc-hub.

## 1. Nettoyage sans modification du produit

| Cible | Décision | Vérification |
|---|---|---|
| `.gitkeep` | Retirer | Vide, dossier désormais rempli |
| `.ruff_cache/`, `infra/__pycache__/` | Retirer hors exécution des outils | Caches régénérables |
| `.blocked-port-20261230131603.local` | Retirer après contrôle de l’ancien démarrage | Marqueur de 4 octets daté. Aucune référence trouvée dans les scripts actuels. |
| `.connector-lock.local` | Laisser en place pendant la session | Vide, pas de référence trouvée dans le code actuel. Un verrou vide peut avoir une fonction. Vérifier les processus et le démarrage Windows avant retrait. |

## 2. Artefacts temporaires à trier avant suppression

Les douze répertoires de préparation sous runner contiennent 125 fichiers totalisant 229 409 199 octets, soit 218,8 Mio. Les trois archives ci-dessous expliquent presque tout. Les totaux ne doivent pas être additionnés une seconde fois.

| Cible | Contenu et condition de retrait |
|---|---|
| `runner/build-08c143cecbff4fb6bc040821f0f40c4d.local/v2.tar` | Export Docker de 76 294 144 octets |
| `runner/build-c1b0f872fa004be3833510c10e070b4a.local/sc-runner.tar` | Export Docker de 76 311 040 octets |
| `runner/feed-7a3e5259466e4854b41248a744625255.local/feed.tar` | Export Docker de 76 299 264 octets, accompagné de son empreinte |
| Autres `runner/build-*.local/` et contenu adjacent aux exports | Copies de construction créées par les scripts. Comparer les versions avant purge. Conserver une copie de la dernière version fonctionnelle reproductible et du retour arrière. |
| `runner/build.local/` | Ancien agent, benchmark et copie SC-Hub-1. Comparer avec tests/atlas-legacy et les originaux sur Ubuntu avant archivage. |
| `enroll-42cadb8d8c1742afb672f1e30ea5cdc4.local/` | Copies de configuration SSH créées par [enroll.ps1](infra/enroll.ps1). Sauvegarde sensible. Vérifier le besoin de restauration, conserver la copie nécessaire hors dépôt dans un emplacement protégé. |

Les scripts [build-v2](infra/build-v2.ps1), [build-runner](infra/build-runner.ps1) et [stage-feeds](infra/stage-feeds.ps1) créent de nouveaux dossiers. Prévoir un nettoyage ciblé du dossier créé par chaque invocation uniquement après succès et vérification du transfert. Aucun effacement global des fichiers .local.

## 3. Code à retirer ou remplacer

| Fichier | Diagnostic | Action recommandée |
|---|---|---|
| `tests/multisite.py` | Attend dashboard.sources, deux clés fr/ar et une sélection par keys. [L’API](backend/hub/api.py) et [le lancement actuel](backend/hub/services.py) utilisent le catalogue, les identifiants et les révisions. | Retirer la commande des instructions actives, notamment de [validation-confidentialite.md](validation-confidentialite.md). Remplacer par un scénario isolé avec prévisualisation, trois sources, livraison, reprise et clôture. Archiver le scénario historique. |
| [backend/hub/feeds.py](backend/hub/feeds.py) | Fonction published(text, atom) sans appel trouvé. Le parseur utilise timestamp directement. | Retirer ce seul wrapper après tests. Préserver published(value) dans [extraction.py](backend/hub/extraction.py), encore utilisée par le HTML. |
| `infra/ubuntu/activate-v2.sh` | Transition ponctuelle de pilot vers catalogue-v2. La version courante est feed-url-v1. | Sortir du parcours d’installation courant et archiver avec la documentation de migration. |
| `tests/atlas-legacy`, `tests/atlas_scrapy.py`, `infra/ubuntu/bench.sh` | Dépendent du moteur ou de l’image historique pilot. Le profil Scrapy de compose.atlas.yaml la référence encore. | Isoler comme patrimoine de test. Porter le benchmark et la couverture bilingue sur le moteur v2 avant de retirer le profil et l’image historiques. Conserver les services db et tests de compose.atlas.yaml. |
| [runner/private_link.py](runner/private_link.py) | Chat et start_chat servent à l’ancien agent Atlas. Diagnostic et probe relèvent de l’ancien transport. Le module contient aussi Local, Quiet, Server, local et isolated requis actuellement. | Extraire les éléments historiques avec leurs consommateurs. Ne pas supprimer le module. Vérifier en particulier [links.sh](infra/ubuntu/links.sh) et les tests du lien privé. |
| [backend/hub/planning.py](backend/hub/planning.py), [services.py](backend/hub/services.py) | Ancienne sélection par Source.authorized, groupe et clés. La campagne manuelle utilise Site et sa qualification. Les tests historiques utilisent [test_support.py](backend/hub/test_support.py). | Remplacer l’ancien chemin lors de la reprise de la programmation. Conserver clock, tick, expiration des tâches, modèles et migrations. Porter les tests avant de retirer leurs doublures. |
| [tests/catalogue_live.py](tests/catalogue_live.py), [browser.py](tests/browser.py), [workspace.py](tests/workspace.py) | Recouvrement partiel des contrôles de connexion et d’interface. Les dossiers, contrôles de confidentialité et parcours couverts diffèrent. | Mutualiser l’authentification et les sélecteurs. Préserver les assertions spécifiques. Aucune suppression intégrale justifiée par le seul recouvrement. |

## 4. Ubuntu

| Cible | Décision et condition |
|---|---|
| `~/sc-hub-1/scrapy/html_structure_analyzer.py` | Doublon exact confirmé par empreinte de `scrapy/project/crawler/crawler/html_structure_analyzer.py`. Conserver cette dernière, importée par site_discovery.py. Vérifier les appels directs hors projet avant de retirer la copie racine. |
| `~/sc-hub-1/scrapy/project/crawler/html_structure_analyzer.py` | Troisième version différente. Comparer ses fonctions avant de l’archiver. |
| `~/sc-hub-pilot/docker-v1/`, `catalogue-v2.S9tMfRb1/`, `feeds.hemPoVI3/` sous le même parent | Environ 73 Mio chacun. Anciens lots de préparation. L’agent actuel démarre depuis une image Docker. Vérifier qu’aucune archive de reconstruction unique ne s’y trouve. |
| `~/sc-hub-1/network-privacy/` | Trois sauvegardes candidates à l’archivage, compose.yaml.bak et les deux scripts d’audit .bak-20261220-160715. Conserver le dossier actif et ses fichiers Compose. |
| `sc-hub-local`, `sc-hub-diagnostic`, `sc-hub-feed-reader.pre-v4`, `sc-hub-feed-relay.pre-v4` | Arrêtés au relevé de l’audit. Vérifier leurs montages, les scripts de restauration et le besoin de retour arrière avant retrait ciblé. Ne pas purger les volumes. |
| `sc-hub-feed-reader.pre-feed-url` | Garder pour l’instant. Le dernier script de mise à jour l’utilise pour restaurer le lecteur précédent. |
| `scrapy-engine` et `scrapy-tor` | Configurés avec sleep infinity. Ils peuvent servir à des commandes ponctuelles. Avant de les retirer du démarrage permanent, vérifier les dépendances des tests historiques et de la surveillance. |
| Anciens JSON de tests et de découverte, `/opt/sc-hub-runner`, autres lots de préparation | Classer par origine et usage. Le fait que le portail ne les consulte pas ne suffit pas à justifier leur suppression. |

## 5. À protéger et à corriger

- Conserver .env, .vpn.local, runtime.local, backup.local, les configurations de démarrage et les sauvegardes protégées. Les fichiers design.local peuvent être des références de conception.
- Garder l’agent, le lecteur, le relais et le pipe actifs. Les versions html-v4 et feed-transport restent utilisées à côté de feed-url-v1. Conserver les composants réseau, les volumes et les services d’infrastructure annexes sans propriétaire confirmé.
- Le minuteur de purge est actif. Sécuriser le script de maintenance exécuté avec privilèges avant de réorganiser son répertoire. Ne pas supprimer tm.sh ni trace-manager.
- Conserver les scripts setup, install-container, launch, links et les mises à niveau successives tant que l’installation directe de la version courante et son retour arrière n’ont pas été éprouvés sur un hôte vierge.
- Conserver les sources, publications, recherches, migrations et le chemin d’import OMC jusqu’à décision explicite sur la reprise des contenus. Un import spécifique à une source peut être isolé des opérations courantes sans perte de sa provenance.
- Dater les documents historiques. Mettre à jour README, dockerisation, validation et problemes-produit pour qu’une ancienne recette ne soit pas exécutée comme procédure actuelle.

## 6. Ordre de réalisation

1. Créer un état de référence contrôlé, hors secrets. Le relevé Git local ne donne aucun fichier suivi sous Sc-hub. Préserver séparément les modifications utiles sur Ubuntu.
2. Retirer les caches et le fichier vide. Comparer les artefacts et les copies de code. Vérifier qu’aucune construction ou mise à jour n’est en cours.
3. Remplacer la recette multisite périmée, nettoyer le wrapper RSS puis rejouer Django en environnement Atlas isolé, runner_v2, html_runner, review_gate, feed_worker et feed_tls.
4. Éprouver la reconstruction et le retour arrière. Sortir ensuite les anciens scripts, images et répertoires de préparation du chemin courant.
5. Vérifier la liaison, les six vues et les compteurs par rapport à l’instantané pris avant nettoyage. Ne déclencher aucune campagne pour tester un simple ménage.
