# Relevés SSH filtrés du 29 décembre 2026

Heures UTC renvoyées par l’hôte désigné par l’utilisateur. Sessions non interactives, contrôle strict de clé d’hôte, sans apprentissage automatique ni transfert d’agent. Aucune adresse, identité de connexion, sortie brute de journal ou valeur d’environnement conservée.

| Réf. et heure | Méthode | Résultat synthétique |
|---|---|---|
| S1 22:43:23 | os-release, uname -r, uptime -p, nproc | Ubuntu 26.04.1 LTS, 7.0.0-48-generic, 2 h 06, 4 processeurs disponibles |
| S2 22:43:23 | free -m, df -hT, lsblk | RAM 6827 Mio dont 1685 utilisés et 5142 disponibles. Swap 4095 Mio, 0 utilisé. Disque 119,2 Gio, LVM ext4 58,1 Gio. Racine 57 Gio dont 23 utilisés, 32 libres, 43 %. /boot 10 %, EFI 1 % |
| S3 22:43:23–45 | systemctl --failed et list-units, ps trié par mémoire, uptime | 0 unité défaillante, 27 services actifs en cours. MainThread 5,6 % mémoire, ollama 3,3 %, dockerd et rustfs 1,5 % chacun. Charge 1/5/15 min de 0,12 / 0,15 / 0,13 |
| D1 22:43:23–45 | docker --version, docker compose version, docker ps -a avec format limité, stat du socket, sudo -n -l | CLI 29.10.2 et Compose v5.8.1. Lecture API Docker refusée, socket 0660. Liste sudo non interactive indisponible, sudo -n true en échec. Aucun inventaire privilégié obtenu |
| N1 22:43:45 | ip -br addr, ip route en IPv4 et IPv6, resolvectl status | Interface Ethernet privée active, Wi-Fi inactif, docker0 et six autres ponts actifs, une route par défaut par famille. Deux lignes DNS Servers |
| N2 22:43:45–22:44:53 | ss -Hlntu, classement par famille et portée | TCP 22 toutes interfaces IPv4/IPv6. TCP 53, 11434, 37499, 41021, 54699, 61209 sur boucle locale. UDP 53 et 323 en boucle locale, 546 sur adresse spécifique |
| H1 22:43:45–22:45:44 | systemctl is-active, directives lisibles de sshd_config et fragments, sshd -T, droits de lecture UFW | ssh, fail2ban, ufw, systemd-resolved actifs. UFW activé dans ufw.conf, règles utilisateur illisibles. Unité nftables inactive. Clés publiques activées, connexion root, mot de passe et clavier interactif désactivés dans les directives lues, MaxAuthTries 3. sshd -T termine avec code 1 |
| H2 22:43:45–22:45:44 | getent passwd agrégé, apt list --upgradable, timedatectl show, systemctl show | 1 entrée UID de 1000 à 65533. 7 mises à niveau listées dont 0 ligne contenant security. Dernier marqueur de mise à jour des index le 28 à 04:40 UTC. Synchronisation NTP positive, dernier résultat du service apt-daily-upgrade réussi |
| J1 22:44:53–22:45:44 | journalctl sur 24 h, priorité err et plus grave, comptage par unité | 13 entrées visibles dont 7 chrony, 2 init.scope, 1 apt-daily-upgrade, 3 sans unité attribuée. 0 erreur dans le filtre docker, 0 occurrence Failed password dans le filtre ssh. chrony actif |
| A1 22:43:45–22:45:44 | find borné à 4 niveaux, os.walk de /opt/africa-chain, systemctl list-unit-files filtré | Répertoire 0755, 0 sous-répertoire, 0 fichier, 0 erreur de parcours. Aucune unité nommée africa-chain. Un manifeste sous /opt en 0640, contenu non obtenu. Quatre manifestes lisibles sous le répertoire personnel, aucun ne contient le littéral africa-chain |
| A2 22:44:53 | ps -eo comm filtré | 6 processus postgres, 1 redis-server, 1 python, 1 docker-proxy. Aucun nom correspondant à gunicorn, celery, next-server, nginx, traefik, caddy dans ce filtre |
| B1 22:44:53–22:45:44 | systemctl list-timers --all filtré, find /var/backups au premier niveau | Seul dpkg-db-backup.timer correspond aux motifs de sauvegarde. Aucun nom contenant africa dans la liste accessible de /var/backups |

Les filtres réduisent la collecte. Un résultat nul ne renseigne ni sur les espaces de noms isolés, ni sur les services distants, ni sur les journaux non autorisés.


## D2 · 29 décembre 2026 à 23:01 UTC

Le propriétaire confirme le rôle de test en préproduction et la délégation sudo après authentification. La consultation de docker version sous sudo confirme le moteur 29.10.2. Le premier format de docker inspect a échoué. Aucun inventaire détaillé ne peut être déduit de cette première tentative.

## D3 · 29 décembre 2026 à 23:08:59 UTC

La seconde inspection authentifiée complète D1, H1 et A1. Les limites d’accès antérieures décrivent les sessions sans sudo.

| Contrôle | Résultat filtré |
|---|---|
| docker ps -aq puis docker inspect | 8 conteneurs recensés, tous en cours, compteur de redémarrage nul et mode privilégié désactivé. Sept lectures détaillées ont échoué, avec récupération de quatre champs par conteneur. Une seule identification détaillée, la passerelle Tor, déclarée saine par sa sonde. |
| Limites mémoire et docker stats | Quatre limites explicites de 128 Mio, 256 Mio et deux fois 1 Gio. Quatre valeurs de limite nulles. Utilisation par conteneur entre 1,84 et 389 Mio lors de la mesure. |
| docker volume, network et image ls -q | 4 volumes, 9 réseaux et 11 entrées d’images. Le nombre d’entrées ne garantit pas autant d’images distinctes. |
| Lecture filtrée du manifeste sous /opt/infrastructure | Noms déclarés pour PostgreSQL, Redis, RustFS, un réseau interne et trois volumes de données. Aucun rattachement applicatif établi. |
| ufw status verbose, iptables et ip6tables -S, nft list tables | UFW actif. Refus par défaut des entrées et du transit, sorties autorisées. Autorisation TCP 22 visible. Politiques INPUT et FORWARD à DROP, OUTPUT à ACCEPT dans les deux familles. Cinq tables nftables. Exposition externe non testée. |
| sshd -T | Authentification par clé activée. Mot de passe, clavier interactif et accès root direct désactivés. Trois tentatives au maximum. Configuration globale, sans simulation de conditions propres à un client. |

Le contrôle des conteneurs a été partiel malgré la réussite de la session sudo. Le filtre de restitution ne permet pas de préciser la cause des sept erreurs de lecture détaillée. Les compteurs ne démontrent ni la santé applicative ni l’historique complet des redémarrages.
