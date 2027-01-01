# Serveur indiqué comme Sc-hub

La session SSH a abouti après autorisation réseau. La machine répond sous Ubuntu 26.04.1 LTS, noyau 7.0.0-48-generic. Elle dispose de quatre processeurs logiques accessibles. Démarrage récent, environ deux heures avant la visite. Les 27 services en cours incluent SSH, cron, Docker, containerd et Fail2ban. Aucune unité systemd défaillante à l’instant du relevé (S1–S3).

Le répertoire /opt/africa-chain existe en mode 0755. Son parcours a renvoyé zéro fichier et zéro sous-dossier, sans erreur. Aucune unité au nom recherché et aucun manifeste lisible identifié comme Africa-Chain (A1). Le propriétaire confirme que Sc-hub sert aux tests de préproduction et reste en développement. Cette déclaration précise le rôle de la machine sans établir la présence du site web. Une image sans copie locale des sources, un autre chemin et un autre hôte restent des hypothèses (INF-01).

[Preuves SSH filtrées du 29 décembre 2026](../evidence/infrastructure/observations.md) · [Registre](../04-risks-and-recommendations/critical-findings.md)


Le [complément SC-Hub-1](sc-hub.md) précise les quatre services déclarés dans les fichiers distants, les huit unités de portée Docker et les limites de leur attribution.
