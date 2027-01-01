# SC-Hub · Pilote local

[Nettoyage et reprise](nettoyage-2027-01-01.md) · [Validation RSS et Atom par URL](validation-flux-url.md)

[Qualification HTML avec Scrapy et Qwen sur Ubuntu](qualification-html.md)

[État du produit et priorités de correction](problemes-produit.md)

## Interface du portail

Le [portail privé](http://127.0.0.1:3170/) ouvre la vue d’ensemble. Les six écrans proviennent du [frontend Next.js](frontend/app/page.tsx). Le dossier local de maquette ne fait pas partie de l’image Docker.

- **Sources** permet de trier les fiches et de préparer une sélection pour **Campagne**. Cliquer sur le nom ouvre la fiche et ses actions. Les filtres avancés donnent accès aux dossiers documentaires et aux archives.
- **Publications** propose les vues Lecture et Tableau. La touche `/` active la recherche, `j` et `k` changent de publication. Les favoris et les indicateurs de lecture sont enregistrés par compte dans PostgreSQL. Les liens externes ouvrent directement le site de l’éditeur.
- **Planification** affiche les échéances connues à l’heure du Maroc. Les créations restent suspendues en pilote manuel.
- **Infrastructure** interroge le portail toutes les dix secondes et trace jusqu’à 60 relevés par visite. Le bouton Figer suspend la consultation sans arrêter le serveur.

Après une modification du frontend, reconstruire le service depuis `Sc-hub/` avec `docker compose up -d --build --no-deps --wait web`. Pour contrôler les six vues sur le catalogue courant sans campagne, utiliser `docker compose run --rm --no-deps tools python tests/workspace.py`.

## Flux RSS et Atom

Dans **Sources → Qualifier**, choisir un format de lecture pour une rubrique unique. Indiquer le chemin XML et le préfixe des articles sur la même origine HTTPS, par exemple `/feed.xml` et `/news/`. Une fiche doit cibler les actualités ou les communiqués, sans extrait. Le diagnostic local ne valide aucun droit. Le transport de campagne est limité aux flux RSS et Atom autorisés, après contrôle de la sortie.

Le [traitement serveur](backend/hub/feeds.py) accepte RSS 2.0 et Atom en UTF-8, avec date et langue explicites. Par défaut, le portail demande les dix derniers jours calendaires, aujourd’hui compris, en heure de Casablanca. Le lecteur vérifie le flux complet puis trie les publications de la période de la plus récente à la plus ancienne et en retient dix au maximum par flux. Sans filtre, il garde les dix premières dans l’ordre du flux. Aucun article n’est ouvert. Un doublon contradictoire ou une entrée hors périmètre invalide le lot. Le document est limité à 512 Kio et 500 entrées. Pour Atom, la date de mise à jour sert de repli si la date de publication manque. Avec une période, le jour retenu correspond à l’heure de Casablanca. Sans période, le jour indiqué par le flux est conservé. Le bilan signale les entrées distinctes examinées, celles qui correspondent à la période, le dépassement du plafond et les flux dont la date la plus ancienne est postérieure au début demandé. Un résultat vide ne prouve pas l’absence de publications dans les archives. La sélection ne supprime aucune publication antérieure.

La mise à niveau Ubuntu `infra/ubuntu/upgrade-period-v1.sh` utilise l’image HTML v4, le lanceur de référence, `feeds.py` et `catalogue.py`. Elle sauvegarde le lanceur sous `/root/sc-hub-before-period-v1`. Restaurer une API et une interface compatibles si l’agent est rétabli en v4.

La [recette en navigateur](tests/feed_browser.py) utilise un projet Docker distinct sans port publié, avec trois domaines fictifs, une politique simulée dans le seul [contrôleur de test](tests/feed_lab.py) et PostgreSQL en mémoire. Elle nécessite les images locales `sc-hub-tools` et `sc-hub-runner:catalogue-v2`.

```powershell
docker compose -f compose.feeds.yaml up --build --exit-code-from browser
docker compose -f compose.feeds.yaml down
```

[Plan de construction](plan-construction-sc-hub.md) · [Cadrage](rapport-cadrage-sc-hub.md) · [État des essais](validation.md)

## Revue documentaire

Le [rapport des 18 sources](qualification-18-sources.md) décrit le lot initial. Dans **Sources → Dossier**, corriger les constats puis enregistrer avant de passer à **Revue**. La validation documentaire ne change aucun droit opérationnel. Les liens externes s’ouvrent depuis le navigateur de l’administrateur.

Pour synchroniser le [lot documentaire](backend/hub/research_data.json) sur un catalogue existant après reconstruction des images et migration, simuler puis appliquer depuis `Sc-hub/`.

```powershell
docker compose exec -T api python manage.py import_research
docker compose exec -T api python manage.py import_research --apply
```

L’import exige un lot non vide et des URL distinctes correspondant à des fiches non archivées. Il conserve chaque champ de premier niveau modifié manuellement, y compris la totalité de la liste ou de la matrice éditée. Un changement importé rouvre la revue. Les tests de navigation en lecture seule du lot initial se lancent avec `docker compose run --rm --no-deps tools python tests/browser.py --research`.

Exécuter les commandes depuis `Sc-hub/` avec PowerShell, Docker Compose, Tailscale et OpenSSH. Les ports HTTP du poste écoutent uniquement sur sa boucle locale. Le catalogue accepte les URL saisies par l’administrateur. Le mode manuel accepte de 1 à 10 fiches admissibles. Le pilote prioritaire en retient trois. Voir la [matrice de qualification](qualification-pilote.md).

## Premier démarrage sur un poste vierge

```powershell
docker run --rm --network none -v "${PWD}:/app" -w /app python:3.12-slim python -B infra/init.py
docker compose build web api clock tunnel tools
docker compose up -d --wait db api clock web bridge
docker compose run --rm -T tools printenv INITIAL_PASSWORD | docker compose exec -T api python manage.py initadmin
```

La première commande refuse de remplacer un fichier existant. Le compte applicatif `admin` est distinct du compte Ubuntu. Trouver le mot de passe initial dans `.env` à la ligne `INITIAL_PASSWORD`. Le fichier est exclu de Git et doit rester privé. Pour changer le mot de passe, utiliser `docker compose exec api python manage.py changepassword admin` et adapter les tests locaux. Laisser le tunnel arrêté jusqu’à l’association du poste et du serveur. Aucun Python, Node ou navigateur de test à installer sur les hôtes.

## Connexion de développement par Tailscale

Sur le poste associé, la tâche **SC-Hub - Dev** lance `infra/start.ps1`. PowerShell attend Docker Desktop en relançant Compose, ouvre le portail et transmet au conteneur uniquement l’état Tailscale du PC et du pair attendu. Le fichier local expire après 45 secondes. Le service Docker **tunnel** vérifie les deux identités et la clé SSH, supervise les reconnexions et transfère le flux de la boucle locale Ubuntu 18725 vers **bridge:8080**. La passerelle ne publie aucun port sur Windows. Seul le portail écoute sur 127.0.0.1:3170.

Utiliser `ssh sc-hub` pour l’administration via Tailscale. Réserver `sc-hub-lan` au dépannage sur le réseau domestique. Le compte de collecte est limité à la commande fixe de lancement et à la redirection prévue. Le collecteur Ubuntu s’exécute sans privilèges avec `--network none`. Les échanges passent par deux sockets Unix limités au relais local et à la sonde indépendante. Le jeton passe sur l’entrée standard SSH.

**Collecte réelle bloquée.** Consulter [le lot 4 bis](plan-confidentialite.md) et [sa recette](validation-confidentialite.md). Dans Infrastructure, « Vérifier maintenant » lance une sonde externe fixe et ne modifie aucune autorisation.

Sur un poste déjà associé, Docker Desktop doit démarrer à l’ouverture de session. Pour réinstaller la tâche puis la lancer, exécuter depuis Sc-hub les commandes suivantes.

```powershell
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File infra/logon.ps1
Start-ScheduledTask -TaskName 'SC-Hub - Dev'
```

Après une erreur de clé ou de politique, vérifier l’identité et les droits avant de retirer le blocage avec `docker compose exec tunnel unlink /state/blocked`. Voir [déploiement et reprise](dockerisation.md).

## Ajouter une URL

Ouvrir **Sources → Ajouter une source**. Indiquer l’URL de la rubrique et son nom. Renseigner l’éditeur, le groupe, la langue ou les deux langues, la nature des publications, la priorité, le budget de pages et le délai minimum. Consigner les conditions de collecte et indiquer si les extraits sont autorisés. Le formulaire ne contacte pas le site. Les paramètres de requête et fragments sont écartés par refus de la saisie pour ce premier pilote. Une URL en double est signalée.

Le catalogue propose recherche, filtre linguistique, modification, archivage et restauration. Les sites saisis restent à qualifier. Le délai et le budget sont des paramètres préparatoires. L’activation demandera un plan d’extraction adapté, la validation du trajet réseau et des droits, le contrôle des adresses réellement résolues et des redirections et la régulation par domaine. Le contrôle syntaxique fait à la saisie ne remplace aucun de ces contrôles.

## Préparer une qualification hors ligne

Pour RSS et Atom, suivre la [validation technique sur fichier autorisé](qualification-pilote.md#validation-technique-depuis-sources). Le contrôle de version et la décision sur les droits sont distincts.

Dans **Sources**, ouvrir **Qualifier** sur une fiche non archivée. Ajouter une ou plusieurs rubriques avec un chemin sur le domaine de la fiche, par exemple `/actualites/`. Chaque rubrique peut conserver des sélecteurs CSS distincts. Les limites de pages et le délai sont communs à la fiche. Laisser les droits à vérifier en l’absence de justificatif.

Pour essayer le formulaire, saisir `article a` pour les liens, `h1` pour le titre et `time` pour la date. Ouvrir **Tester les sélecteurs hors ligne**, coller deux fragments autorisés et choisir **Tester le plan**. Revenir au catalogue sans enregistrer pour abandonner l’exemple. Le test accepte des fragments HTML expurgés de 60 000 caractères maximum chacun et ne conserve aucun extrait fourni. Les sélecteurs acceptent les balises, les classes, les identifiants et les relations simples.

Le résultat contrôle les valeurs extraites localement. Il ne certifie ni la rubrique distante ni le trajet réseau. Les droits déclarés nécessitent une référence et une confirmation. Une modification du périmètre suspend les droits accordés. Le changement d’URL efface les rubriques précédentes. La version augmente lors d’une modification et seule la configuration actuelle est conservée. Le blocage externe reste obligatoire.

## Utilisation

1. Ouvrir [SC-Hub](http://127.0.0.1:3170/) puis **Campagne → Vérifier le pilote prioritaire**. Django examine les fiches non archivées et retient jusqu’à trois fiches admissibles, selon leur priorité de collecte avec tirage au sort en cas d’égalité.
2. Pour une sélection manuelle, cocher de 1 à 10 fiches, choisir les dates incluses puis **Contrôler ma sélection**. Chaque budget est plafonné à dix pages, découverte comprise. Les exclusions sont affichées avant confirmation.
3. Depuis **Infrastructure → Vérifier maintenant**, contrôler le trajet RSS/Atom. La validation dure au plus cinq minutes. Un flux sans qualification ou autorisation reste bloqué. La programmation et le transport HTML restent suspendus.
4. **Publications** filtre les fiches courantes par source, langue, type et date. **Infrastructure** indique l’état de la liaison et de la sonde.

## Agent catalogue v2

Le [transport RSS et Atom](transport-ubuntu.md) utilise un lecteur sans réseau IP et un relais de sortie réservé à la passerelle. Le diagnostic emprunte le même trajet. Les images de la première installation v2 ne suffisent pas à assurer cette fonction.

## Tests et arrêt

```powershell
docker compose -f compose.atlas.yaml up --build --exit-code-from tests
docker compose -f compose.atlas.yaml down
docker compose -f compose.atlas.yaml run --rm -T --no-deps scrapy
docker compose run --rm tools python tests/test_tunnel.py
docker compose run --rm tools python tests/browser.py --infra
docker compose run --rm tools python tests/browser.py --preview
docker compose run --rm tools python tests/browser.py --qualification
docker compose run --rm tools python tests/check.py
docker compose run --rm tools python tests/browser.py --pilot
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File infra/restore.ps1
```

Le contrôle Playwright utilise Chromium. Atlas utilise un réseau Docker interne et une base temporaire. Le test Scrapy utilise l’image catalogue-v2 construite par infra/build-v2.ps1, sans réseau. Le benchmark s’exécute avec `docker compose -f compose.atlas.yaml run --rm -T --no-deps scrapy python bench.py 2`. Le test --pilot vérifie le refus du lancement sur le catalogue actuel. La restauration vérifie les données dans un PostgreSQL temporaire isolé.

Pour arrêter le pilote après les travaux en cours, utiliser `Stop-ScheduledTask -TaskName 'SC-Hub - Dev'` puis `docker compose stop`. Conserver le volume PostgreSQL.
