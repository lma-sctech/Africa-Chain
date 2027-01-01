# SC-Hub · Bilan du nettoyage et priorités produit

> État historique. Voir le [bilan du 1er janvier 2027](nettoyage-2027-01-01.md) et [l’audit](audit-collecte-2027-01-01.md) pour les décisions actuelles.

31 décembre 2026 · [Portail local](http://127.0.0.1:3170/) · [Audit avant intervention](audit-hardcodes-et-donnees-fictives.md)

## État vérifié

> Mise à jour du P0 réseau dans le [compte rendu de mise en service](transport-ubuntu.md). Les constats ci-dessous décrivent le point de départ.

Le portail Docker courant contient 18 sources, 9 publications attribuées à l’OMC, aucune campagne, aucune tâche et aucune programmation. Les six vues sont accessibles. L’agent v2 signale son isolation et l’absence du transport catalogue. La dernière vérification de passerelle est indisponible. La collecte externe reste bloquée.

La prévisualisation manuelle sur World Steel Association, SteelOrbis et Fastmarkets a contrôlé un plafond cumulé de 30 pages. Aucune des trois fiches n’était admissible. Le bouton de lancement est resté désactivé. Aucune requête de collecte n’a été envoyée.

## Modifications livrées

- **Django** — Retrait des choix Atlas du modèle, de la route de création de profils fictifs et des branches de campagne et d’ingestion sans périmètre. La [migration 0007](backend/hub/migrations/0007_catalogue_reading.py) conserve les sources et rattache les lectures et les favoris au compte.
- **Publications** — Retrait de l’illustration générique. Attribution lue sur la source, groupes issus de la relation avec la fiche, marques persistantes par compte et actions groupées. Les anciennes marques volatiles ne sont pas récupérables.
- **Catalogue** — Nouvelle fiche sans groupe, langue, type, priorité, nombre de pages ou délai préremplis. L’import documentaire accepte des lots de taille variable et contrôle chaque URL. Les fiches existantes restent inchangées.
- **Campagne** — Classement par priorité des fiches admissibles puis tirage au sort à égalité. Les plafonds proviennent du pilote Django. Le plafond de trois sources et dix pages par source est conservé.
- **Infrastructure** — État de collecte fourni par l’API, horodatage de la réponse Django, contrôle PostgreSQL, signal de l’agent et installation de Scrapy distingués. La vue affiche une vérification indépendante de sortie comme inconnue quand seule l’isolation est signalée. Rafraîchissement toutes les dix secondes.
- **Environnements** — Jeux de test Django exclus de l’image courante. Ancien agent et maquette locale déplacés sous `tests/atlas-legacy/`. Suppression des scénarios d’écriture Atlas sur le port du portail. Les scripts du dépôt ciblent désormais l’agent v2 pour les futures installations. Aucun redéploiement Ubuntu pendant ce nettoyage.

## Problèmes à corriger dans l’ordre

| Priorité | Problème observé | Critère de résolution |
|---|---|---|
| P0 | Le lecteur Ubuntu ne fournit pas le transport catalogue. La politique de sortie est fermée et les preuves DNS et de blocage direct manquent. | Vérifier séparément le lecteur, la passerelle et les contrôles réseau. Refuser toute sortie si une preuve manque, expire ou devient contradictoire. Une sonde positive seule doit rester insuffisante. |
| P0 | Les 18 configurations reprennent les mêmes valeurs initiales. 17 fiches n’ont aucune qualification opérationnelle. | Valider pour chaque source retenue les rubriques, langues, formats, droits, fréquence et champs. Afficher les motifs d’exclusion par fiche. Conserver inactives les autres sources. |
| P0 | Les 9 notices OMC proviennent d’un import manuel spécialisé. Le chemin enregistré couvre 2026. | Vérifier le flux et la portée de la nouvelle année. Réconcilier les preuves avec la fiche documentaire. Valider depuis le portail une lecture puis une relecture sans doublon, attribution maintenue, sans extrait ni programmation. |
| P1 | La programmation réelle reste suspendue. | Après une campagne manuelle validée, appliquer les mêmes contrôles à chaque échéance, gérer les groupes, l’heure de Casablanca, les échéances manquées et la clôture de revue. |
| P1 | Le tableau de bord recharge toute la bibliothèque toutes les quatre secondes. Le navigateur filtre et pagine. | Séparer les compteurs et la liste. Filtrer, trier et paginer en base. Vérifier sur un volume représentatif que les réponses restent bornées. |
| P1 | Le signal de l’agent ne prouve pas la fraîcheur de chaque mesure. Le disque est celui visible par l’agent. | Horodater les mesures à la production, ignorer les doublons et indiquer le volume réellement mesuré. Tester une coupure puis une reconnexion. |
| P2 | Enrôlement et installation dépendent encore du poste, des alias SSH et de chemins Ubuntu spécifiques. Les scripts modifiés n’ont pas été déployés sur le serveur. | Centraliser la configuration par environnement, conserver les contrôles de clé et tester une installation v2, un redémarrage et le retour arrière. |

## Contrôles effectués

- 45 tests Django réussis dans le projet Docker isolé, dont la séparation des favoris entre comptes. Base de test détruite et environnement arrêté.
- Construction Next.js et TypeScript réussie. Aucune migration supplémentaire détectée par Django. Services API, horloge et portail recréés et sains.
- Parcours Chromium en lecture seule sur les données courantes, six onglets et largeurs 1440, 1024, 390 et 360 px. Prévisualisation automatique et manuelle vérifiée séparément.
- Syntaxe des scripts d’installation contrôlée. Aucun test de sortie externe, d’écriture de favoris sur le compte courant ou de campagne réelle pendant cette intervention.
