# SC-Hub — Reprise du développement à distance

## Recette VPN sur le réseau domestique — 30 décembre 2026

**Réussie.** Le filtre reçu sur Ubuntu autorise uniquement le PC de développement à joindre le serveur via Tailscale en TCP sur le port 22. Après vérification du filtre, le blocage global des entrées Tailscale a été levé. OpenSSH par clé reste actif, Tailscale SSH désactivé. UFW et Fail2ban sont actifs. Aucun bannissement SSH en cours lors du contrôle.

Le superviseur Windows a repris automatiquement la liaison. Une seule connexion SSH persistante a été observée entre les adresses Tailscale, avec une écoute distante limitée à `127.0.0.1:18725`. Le portail a confirmé un signal récent, la liaison directe et la disponibilité de Scrapy et d’Ollama. Le dernier incident réseau affiché correspond à la période de blocage initial.

Campagne manuelle déclenchée par l’API locale du portail sur les deux sources fictives déjà qualifiées. Six pages, quatre fiches distinctes dont deux par langue, une modification et trois fiches inchangées en 4,11 secondes. Aucun appel de qualification Qwen requis. La clôture du bilan reste manuelle.

## Reprise avec Tailscale seul — 30 décembre 2026

Une session SSH orpheline gardait le port 18725 après disparition du client. La correction limite les contrôles de présence au compte dédié. Le superviseur réessaie les redirections temporairement indisponibles et conserve le blocage pour les refus d’authentification. Quatre tests du superviseur ont réussi.

Après relance de la tâche Windows puis interruption volontaire de son seul tunnel, une nouvelle connexion SSH entre adresses Tailscale a été observée après neuf secondes. La campagne de contrôle a traité six pages en 5,34 secondes. Les quatre fiches sont restées inchangées. Le bilan a été clôturé et la restauration isolée a confirmé les décomptes. Aucune règle programmée active.

### Redémarrage individuel Ubuntu validé

Le 30 décembre 2026, les journaux UTC montrent la demande de redémarrage à 13 h 23 min 57 s, le début du nouveau démarrage à 13 h 25 min 39 s, Tailscale actif à 13 h 25 min 52 s et la connexion SSH du compte dédié à 13 h 25 min 55 s. Les identifiants de démarrage sont distincts. Le délai total jusqu’à la reconnexion SSH est de 1 min 58 s. Un unique exécutant a été observé. La campagne de contrôle après reprise a traité six pages en 4,88 secondes. Quatre fiches inchangées, aucun doublon, bilan clôturé.

### Redémarrage individuel de Windows le 30 décembre 2026

Windows a démarré à 13 h 38 min 20 s UTC et la tâche « SC-Hub - Dev » a démarré 18 secondes plus tard. Les cinq services Docker sont opérationnels. Tailscale fonctionne en arrière-plan. Le tunnel SSH dédié a établi une première connexion après 2 minutes et plusieurs reconnexions ont suivi. La session établie après 4 min 48 s était toujours active au contrôle de 13 h 47 UTC. Une autre session SSH utilise le réseau local.

Le portail a répondu sur http://127.0.0.1:3170. La campagne fictive a traité six pages et retrouvé quatre publications inchangées sans doublon, deux en arabe et deux en français. La campagne a été clôturée. L’ouverture automatique de l’onglet reste à confirmer par l’utilisateur avant le double redémarrage manuel.

### Accès hors réseau domestique et migration Docker

Le 30 décembre 2026, après confirmation du déplacement par l’utilisateur, SSH et la collecte multisite via Tailscale ont fonctionné hors LAN. La tâche Windows a relancé le tunnel Docker après son arrêt contrôlé. Le double redémarrage physique et la coexistence avec Proton restent à tester. Consulter la [recette Docker](dockerisation.md) pour les commandes actuelles et le périmètre vérifié.

## Point de départ vérifié le 30 décembre 2026

Windows est connecté à Tailscale, sans nœud de sortie. Le service Proton VPN tourne, mais aucun tunnel Proton actif n’a été identifié. Le Wi-Fi porte la route IPv4 par défaut. Aucune mesure de l’IP publique n’a été effectuée. Une connexion SSH locale existe. La tâche Windows « SC-Hub - Dev » tourne déjà. Le fichier d’association locale `.vpn.local` est absent.

Ubuntu dispose de Tailscale et du compte dédié. Le service est actif et attend une authentification (`NeedsLogin`). Aucun pair Linux n’est visible depuis le poste et aucun tunnel n’a été observé sur le port distant 18725. Ne pas réinstaller les composants déjà présents.

## Séquence de validation

1. **Inscrire Ubuntu.** Conserver la connexion LAN de secours. Vérifier le compte Tailscale privé sur Windows. Utiliser le parcours d’inscription existant pour autoriser personnellement `sc-hub-server` dans ce même réseau privé. Garder le serveur protégé pendant la configuration. Ne transmettre ni URL d’inscription ni secrets dans les rapports.
2. **Limiter l’accès.** Vérifier les autorisations effectives et retirer les permissions générales incompatibles avec le pilote. Autoriser uniquement ce PC vers Ubuntu sur TCP 22. Autoriser ensuite les connexions entrantes Tailscale sur Ubuntu en levant le blocage global `shields-up`. Conserver UFW, Fail2ban et SSH par clé. Aucun nœud de sortie, routage de sous-réseau ou changement de routeur.
3. **Associer et vérifier.** Comparer l’identité Tailscale et la clé SSH du serveur à la référence LAN fiable. Vérifier les alias existants avant d’utiliser le mécanisme d’association du dépôt. Établir la configuration locale du superviseur. Contrôler qu’une seule instance utilise le compte dédié et le port 18725 en boucle locale. Interdire tout repli automatique vers le LAN. En cas de refus d’authentification, arrêter les essais et corriger la cause.
4. **Recette sur Wi-Fi domestique.** Vérifier l’adresse Tailscale de destination du processus SSH et le signal récent du serveur dans le portail local. Lancer la campagne fictive sur les deux sources. Attendre quatre fiches sans doublon, puis clôturer. Vérifier que les ports de développement des deux projets restent limités au poste avant de changer de réseau.
5. **Recette hors LAN.** L’utilisateur connecte Windows au partage mobile du téléphone utilisant les données 4G/5G et déconnecte les autres accès au réseau domestique. Garder Tailscale actif. Pour cette première preuve, laisser le tunnel Proton déconnecté. Vérifier le retour automatique de SSH et de l’exécutant sans accès à l’adresse domestique. Rejouer la campagne puis tester une coupure et une reconnexion. Si Proton doit aussi être utilisé, effectuer un essai distinct après cette référence, sans désactiver les protections réseau.
6. **Redémarrages manuels.** Vérifier la persistance des volumes et du modèle Ollama, le démarrage de Docker Ubuntu, la tâche Windows existante et la disponibilité des images locales. L’utilisateur redémarre Ubuntu seul, puis Windows seul, puis les deux au dernier essai, sur le réseau disponible. Valider chaque palier avant le suivant. Conserver un accès physique de secours.

## Critères de réussite

Dans les cinq minutes suivant la disponibilité des deux machines, du réseau et de la session Windows, le portail s’ouvre sur `http://127.0.0.1:3170`, les cinq services SC-Hub répondent et un seul exécutant communique via Tailscale. Aucune commande de démarrage manuelle. Vérifier une échéance manquée ignorée, une échéance future exécutée une seule fois et une campagne manuelle sans doublon. Vérifier l’absence de bannissement déclenché par les essais.

En cas d’échec, conserver le dernier palier réussi, suspendre les tentatives automatiques en erreur et diagnostiquer via l’accès local de secours. Ne pas redémarrer les deux machines tant que les redémarrages individuels ne sont pas validés.
