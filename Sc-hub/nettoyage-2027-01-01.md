# SC-Hub · Bilan du nettoyage du 1er janvier 2027

[Diagnostic initial](audit-collecte-2027-01-01.md) · [Inventaire avant intervention](tri-obsolescence-2027-01-01.md) · [Exploitation et tests](README.md)

## Résultat

Les six services du poste ont été contrôlés après reconstruction de l’API et de l’horloge. Agent, liaison privée et isolation sont signalés actifs. La sortie reste bloquée faute de sonde récente. Aucune collecte externe, aucune modification des droits, aucune campagne sur la base réelle.

| Base du portail | Avant | Après |
|---|---:|---:|
| Fiches | 28 | 28 |
| Dossiers | 28 | 28 |
| Publications | 9 | 9 |
| Campagnes, tâches, règles | 0 chacune | 0 chacune |

## Modifications

- **Poste** — retrait de douze répertoires de préparation du moteur, des caches repérés, de deux marqueurs obsolètes et du répertoire temporaire d’enrôlement sauvegardé. Environ 219 Mio sortis de l’arborescence de travail. La sauvegarde étant sur le même poste, ce chiffre ne représente pas un gain net de disque. Les scripts de construction et transfert nettoient désormais leur propre répertoire après succès.
- **Code** — retrait du wrapper RSS inutilisé, du relais Chat réservé à Atlas et de la sélection programmée historique par clés. Les règles existantes expirent ou passent à leur prochaine échéance sans démarrer de tâche. Clôture de revue et contrôles du cycle de vie conservés. Les modèles et migrations restent intacts.
- **Recettes** — retrait de l’ancien agent Atlas, du scénario multisite incompatible et du lanceur de benchmark v1. Le profil Scrapy utilise catalogue-v2. Le laboratoire RSS et Atom couvre les trois passages. Le workflow GitHub exécute les tests Django via la cible Docker de tests. La CI distante n’a pas été exécutée.
- **Ubuntu** — comparaison des empreintes des trois archives Docker avec les copies Windows, puis retrait des doublons du serveur. Environ 219 Mio d’exports retirés. Anciennes préparations archivées, caches du prototype retirés, doublon exact de l’analyseur HTML et trois fichiers de sauvegarde réseau mis de côté. La version importée par le spider et la troisième variante distincte sont conservées.
- **Conteneurs** — retrait de sc-hub-local, sc-hub-diagnostic et des deux anciens conteneurs pre-v4 déjà arrêtés. Les deux environnements Scrapy historiques ont été arrêtés sans suppression. Le portail continue d’utiliser le runner v2. L’image pilot du poste et trois images temporaires Docker ont été retirées. Aucun volume persistant du portail supprimé.

## Tests effectués

| Vérification | Résultat |
|---|---|
| Django sur PostgreSQL temporaire | 66 tests réussis |
| Tunnel et lien privé | 8 tests réussis |
| Agent catalogue et TLS | 5 tests de chaque suite réussis |
| Relecture HTML, garde URL, lecture FR/AR/EN | Réussies sans réseau externe |
| Benchmark local Scrapy v2 | 2 sources et 100 pages sur boucle locale |
| Chromium sur le laboratoire séparé | 6 créations, puis 1 correction et 5 inchangées, puis 6 inchangées. Clôture à chaque passage. Environnement temporaire retiré. |
| Chromium sur le portail courant | Six vues, prévisualisation et refus des fiches non autorisées contrôlés |

## Sauvegardes et limites

La copie privée Windows est sous `%LOCALAPPDATA%\SC-Hub\avant-nettoyage-20270101`. Elle comprend l’arborescence antérieure, le workflow et le dump PostgreSQL. Empreintes comparées sur 449 fichiers stables, hors deux fichiers d’état dynamique. Lecture du catalogue de l’archive PostgreSQL vérifiée, sans restauration complète. Conserver cette copie hors Git, avec accès limité au compte de confiance.

L’archive administrative Ubuntu est sous `/root/sc-hub-cleanup-20270101`. Elle inclut le code historique, les fichiers mis de côté et les descriptions des conteneurs retirés. Elle exclut les données actives de la passerelle et du moniteur ainsi que les exports Docker conservés sur le poste. Elle ne constitue pas une sauvegarde intégrale du serveur.

Pour une recette historique autorisée seulement, redémarrer le conteneur requis avec `sudo docker start scrapy-tor` ou `sudo docker start scrapy-engine`, puis l’arrêter après usage. L’ancien orchestrateur appelle scrapy-tor. Les scripts Compose historiques peuvent recréer ces services. Le lecteur pre-feed-url reste réservé au retour arrière documenté dans [validation-flux-url.md](validation-flux-url.md).

Les scripts de première installation et leurs diagnostics encore référencés restent disponibles. Aucune mise à niveau de l’image Ubuntu active, aucune modification du routage, des secrets ou de la maintenance privilégiée. Les constats de sécurité de l’audit restent à traiter séparément. Aucun fichier indexé ni commit créé pendant cette intervention.
