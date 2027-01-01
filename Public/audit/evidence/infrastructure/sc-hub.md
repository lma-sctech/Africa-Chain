# Complément SSH · 29 décembre 2026 UTC

| Heure | Vérification filtrée | Résultat |
|---|---|---|
| 22:49:01 | stat et find dans ~/sc-hub-1 | Racine 0775, répertoires scrapy, network-privacy et documentation. Refus de lecture sur le sous-répertoire de données Tor |
| 22:49:01 | Parcours Python des fichiers techniques accessibles, hors données, journaux, caches, environnements et fichiers sensibles, lecture limitée à 1 Mo par fichier | 18 fichiers Python, 8 shell, 4 YAML, 1 Markdown, 1 fichier service recensés. Référence au projet dans le Markdown. Aucun marqueur Wagtail ou api/integrations/v1 détecté |
| 22:49:58 | awk sur les directives Compose, grep ciblé sur le Dockerfile et les exigences, ps agrégé | Quatre manifestes détaillés dans le [rapport SC-Hub](../../02-infrastructure/sc-hub.md). 8 containerd-shim et 1 processus Tor. Aucun résultat dans le filtre de services utilisateur liés au projet |
| 22:51:32 | Comptage de directives par fichier et vérification de lisibilité | Les quatre manifestes retirent les capacités et demandent no-new-privileges. Aucun ports: ni docker.sock. Lecture du manifeste /opt/infrastructure refusée |
| 22:51:32 | systemctl list-units filtré sur les scopes Docker en cours, recherche de dossiers contenant backup | 8 unités de portée Docker et 1 répertoire correspondant au motif de sauvegarde dans l’arbre SC-Hub |

Ces contrôles complètent [les observations système](observations.md). Aucun message de journal, nom de compte, identifiant de conteneur ni contenu de collecte conservé.
