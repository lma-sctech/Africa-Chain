# SC-Hub · Transport Ubuntu des flux RSS et Atom

## Utilisation

1. Ouvrir [Infrastructure](http://127.0.0.1:3170/) et vérifier les signaux de l’agent v2, du tunnel et du lecteur.
2. Cliquer sur **Vérifier maintenant**. La requête HTTPS vise seulement le service de contrôle du projet Tor. Le lecteur ne renvoie ni corps de réponse ni adresse IP au portail.
3. Vérifier le verdict et l’heure de la sonde. Un succès est valable au plus cinq minutes. Un nouveau contrôle invalide le précédent. Une absence de réponse, une relance du lecteur ou une perte de preuve ferme le transport.
4. Depuis **Campagne**, contrôler la sélection. Les droits, la version de la fiche, la qualification et les limites restent contrôlés indépendamment. Il faut trois fiches admissibles pour le pilote. La prévisualisation ne contacte aucun éditeur.

## Ce qui circule

- Le [relais](runner/feed_transport.py) transmet les décisions de Django sur le tunnel applicatif. Le socket de commande du lecteur est absent de l’agent. Le relais enregistre un droit temporaire uniquement sur une réponse de prise en charge de tâche.
- L’[agent](runner/agent_v2.py) et le lecteur ont chacun un espace réseau Docker sans interface IP externe. Le [registre](runner/reader.py) contrôle le jeton de tâche, la durée de 45 secondes renouvelable, le chemin, l’usage unique, le délai par domaine et la taille de réponse. Seul un flux RSS ou Atom est prévu par fiche. Les pages d’articles liées ne sont pas téléchargées.
- Le lecteur établit TLS sur un socket Unix. Le relais de sortie est sur le réseau Docker interne de la passerelle et utilise son adresse numérique déterminée à l’installation. Le nom de l’éditeur est transmis à la passerelle. Le lecteur refuse les redirections, les réponses hors format, les corps compressés et les flux de plus de 512 Kio. Aucun repli direct.
- [Django](backend/hub/privacy.py) compare l’instance signalée par l’agent, celle du relais et la preuve du contrôle courant. Les indications DNS et sortie directe reposent sur ce trajet et l’isolation des conteneurs. Elles ne mesurent pas tous les paquets de l’hôte ou le comportement des services tiers. Un éditeur peut journaliser ses requêtes.

## Exploitation

La commande de construction est `infra/build-v2.ps1`, suivie de `infra/stage-feeds.ps1` pour préparer un dossier SSH distinct. Sur une première installation du transport avec Ubuntu déjà enrôlé, `sudo bash install-feed-transport.sh` depuis ce dossier contrôle l’image et sauvegarde le lanceur. Reconnecter ensuite `docker compose restart tunnel` depuis le poste hors campagne. Le script refuse de remplacer la sauvegarde existante. Ne pas relancer le programme d’installation historique à sa place.

Pour rétablir le lanceur antérieur hors campagne, exécuter `sudo bash install-feed-transport.sh rollback` depuis ce même dossier, reconnecter le tunnel et confirmer le blocage du catalogue. La sauvegarde du lanceur est dans `/root/sc-hub-before-feed-transport/launcher`. Les anciens relais sont conservés pour cette reprise.

En cas de changement d’adresse interne de la passerelle, revalider la cible du relais de sortie avant remise en service. Une adresse périmée doit provoquer un arrêt du trajet. La disponibilité du socket local ne garantit pas une réponse de la passerelle.

## Recette du 31 décembre 2026

Le contrôle Docker sur Ubuntu a confirmé les modes `none` de l’agent et du lecteur et le réseau `tor-app` du relais de sortie. L’installation a contrôlé le refus d’une lecture sans droit et la disponibilité du relais local. La sonde HTTPS du portail a réussi et le redémarrage du lecteur a annulé le verdict. Une tentative ultérieure est restée sans verdict exploitable. Un test de régression couvre la conservation d’un échec au signal suivant. Après correction, la sonde du 31 décembre à 04 h 31 UTC a réussi. Le portail a affiché « Transport RSS/Atom vérifié ». Les six vues ont ensuite été contrôlées avec les anciens relais arrêtés. La cause de la tentative sans verdict reste indéterminée.

La prévisualisation avec trajet vérifié a trouvé 18 fiches à qualifier et à autoriser, dont 17 sans flux configuré. Aucune fiche ne permet de lancer une campagne. Les neuf notices OMC préexistantes ne constituent pas une preuve d’import par le nouveau lecteur.
