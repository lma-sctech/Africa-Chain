# SC-Hub-1 sur le serveur désigné

Inspection SSH du 29 décembre 2026, 22:49–22:51 UTC. Le chemin ~/sc-hub-1 a été indiqué par le propriétaire. Les résultats proviennent de la lecture des fichiers et de compteurs système. Les scripts d’audit et de collecte locaux n’ont pas été lancés.

## Services déclarés sur disque

| Fichier relatif à ~/sc-hub-1 | Rôle déclaré | Mémoire / CPU | Système de fichiers racine déclaré en lecture seule |
|---|---|---|---|
| scrapy/compose.yaml:3–29 | Moteur Scrapy construit localement | 1 Gio / 2 | Non précisé |
| network-privacy/compose.scrapy-tor.yaml:5–35 | Second service Scrapy | 1 Gio / 2 | Non précisé |
| network-privacy/compose.yaml:5–32 | Passerelle Tor | 256 Mio / 0,5 | Oui |
| network-privacy/compose.monitor.yaml:5–46 | Surveillance du proxy, base Python 3.12 slim | 128 Mio / 0,25 | Oui |

Les quatre fichiers déclarent un utilisateur non root, une politique de redémarrage unless-stopped, des réseaux externes, la suppression de toutes les capacités et no-new-privileges. Aucun bloc ports ni référence docker.sock détecté. Le décompte de montages portant le suffixe :ro donne respectivement 0, 0, 1 et 2. D3 confirme pour la passerelle Tor la racine en lecture seule, les capacités retirées et les limites annoncées. Les autres services restent à rapprocher des conteneurs.

## Fonction de la machine

Le Dockerfile Scrapy prend Python 3.12 slim comme base et requirements.txt fixe Scrapy 2.20.0. Les fichiers campaign_manager.py, plan_validator.py et sc-hub-agent.py manipulent du JSON. Le projet comporte des spiders de découverte et d’extraction. Le module pipelines.py inspecté renvoie l’élément. La recherche dans les sources accessibles n’a identifié ni consommateur Wagtail ni route d’intégration Africa-Chain.

Le rapport historique RAPPORT_SECURISATION_UBUNTU.md:177–196 mentionne Africa-Chain dans la préparation des répertoires. Le répertoire /opt/africa-chain est actuellement vide (A1). Le relevé authentifié D3 du manifeste sous /opt/infrastructure confirme les déclarations PostgreSQL, Redis et RustFS. Les huit unités de portée Docker en cours et huit processus containerd-shim indiquent une activité réelle. Ces compteurs ne permettent pas d’associer chaque processus à un manifeste. Le processus Tor observé est compatible avec les déclarations.

L’existence d’un répertoire au nom évoquant des sauvegardes sous SC-Hub-1 ne prouve aucune sauvegarde exploitable d’Africa-Chain. Le contenu privé de la passerelle n’a pas été examiné. [Méthode et relevés](../evidence/infrastructure/sc-hub.md).
