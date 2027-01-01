# Réseau et publication

N1 établit une connexion sur réseau privé, Ethernet actif, une route par défaut IPv4 et une IPv6, des interfaces virtuelles et un résolveur actif. Les adresses exactes sont omises. Aucune cible DNS publique n’est attribuée au projet par les éléments examinés.

N2 distingue le port SSH 22, en écoute sur toutes interfaces des deux familles, des ports TCP locaux, dont 11434 et 53. Seul l’accès SSH depuis le poste d’audit a été démontré. Le relevé ne montre aucune écoute hôte sur 80, 443, 3000, 8000, 5432 ou 6379. Une translation de ports peut ne pas apparaître dans cette liste.

UFW est actif et activé. La session authentifiée D3 confirme le refus par défaut du trafic entrant et du transit, les sorties autorisées et une permission TCP 22. Les politiques INPUT et FORWARD sont à DROP en IPv4 et IPv6. Le statut inactif de l’unité nftables ne décrit pas les règles du noyau. Détail des exceptions iptables/nftables, publication Docker, échanges entre réseaux, certificats et exposition Internet non vérifiés. Aucun balayage externe effectué. Voir SEC-04.

[Preuves SSH filtrées du 29 décembre 2026](../evidence/infrastructure/observations.md) · [Registre](../04-risks-and-recommendations/critical-findings.md)
