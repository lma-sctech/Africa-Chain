# SC-Hub sous Docker

## Recette du 30 décembre 2026

Le poste était hors du LAN selon l’opérateur. Le PC et Docker ont atteint le serveur sur son adresse Tailscale. Le portail a signalé une liaison directe, un signal récent, Scrapy disponible et Qwen présent. Le scénario Atlas a réussi avant et après une interruption du tunnel et après reconstruction de son image. Chaque passage a traité trois pages par site, retrouvé quatre publications inchangées, deux par langue, puis clôturé son propre bilan.

Les 15 tests Django et 4 tests du tunnel, la connexion Playwright, le contrôle de l’onglet Infrastructure et la restauration isolée ont réussi. Le test de charge isolé a traité 100 pages. Les sources étaient déjà qualifiées. Cette recette ne couvre ni une nouvelle inférence Qwen, ni Proton VPN, ni le redémarrage physique simultané. La reprise a été testée par arrêt du tunnel et relance de la tâche de session.

## Association initiale

À effectuer uniquement sur le LAN de confiance pour un nouveau poste. Conserver une connexion de secours. Vérifier la clé d’hôte dans OpenSSH, les clés dédiées et les autorisations Tailscale. Le script d’association monte uniquement une copie de la configuration SSH dans un conteneur hors réseau. Les fichiers de préparation et la sauvegarde restent locaux. Le tunnel a besoin du fichier .vpn.local, de la clé dédiée sc_hub_runner et de known_hosts.

```powershell
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File infra/enroll.ps1 -LanOnly
ssh -t sc-hub-lan "sudo tailscale up --hostname=sc-hub-server --accept-dns=false --accept-routes=false --shields-up"
```

Suivre le lien privé affiché si nécessaire. Après vérification des autorisations limitées au PC vers Ubuntu TCP 22, autoriser les connexions entrantes Tailscale sur Ubuntu avec `sudo tailscale set --shields-up=false`. Vérifier les identités avant de finaliser.

```powershell
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File infra/enroll.ps1 -Preview
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File infra/enroll.ps1
```

## Collecteur en service depuis le 31 décembre 2026

Le serveur utilise quatre rôles. L’agent et le lecteur fonctionnent sous feed-url-v1, le relais sous html-v4 et le pipe sous feed-transport. Voir [le transport](transport-ubuntu.md) et [la mise à jour du lecteur](validation-flux-url.md). Ne pas relancer l’ancienne installation initiale sur ce serveur.

Pour construire et contrôler localement le moteur sans toucher au serveur, exécuter depuis Sc-hub sous Windows avec Docker Desktop actif.

```powershell
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File infra/build-v2.ps1
docker compose -f compose.atlas.yaml run --rm -T --no-deps scrapy
```

Le script build-runner.ps1 transfère les fichiers de l’installation de base dans docker-v2. Il ne déploie pas la chaîne complète. Les scripts install-container, links et les mises à niveau restent liés aux versions initiales. Un retour arrière doit respecter les versions compatibles et les sauvegardes sur Ubuntu. Voir [le bilan de nettoyage](nettoyage-2027-01-01.md).
