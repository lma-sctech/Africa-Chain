# SC-Hub — État du pilote du 30 décembre 2026

> Recettes historiques. Pour les commandes actuelles, consulter le [README](README.md). Les anciennes données de test ne doivent pas être chargées dans le portail.

Ce document décrit les essais synthétiques de développement. Aucune publication réelle n’a été demandée à un site tiers. Les anciens essais dans `~/sc-hub-1` restent séparés.

| Lot | Résultat | Limites |
|---|---|---|
| 0. Liaison | Accès par clé avec vérification de l’hôte. Test aller-retour, fermeture et écoute distante vérifiée sur 127.0.0.1. Relecture des deux sites initiaux, trois pages chacun avec Scrapy 2.20.0 et Qwen. | Le compte ne peut pas appeler Docker sans élévation. Le pilote utilise un environnement Python isolé dans `~/sc-hub-pilot`. SSH utilise encore le compte de développement. |
| 1. Socle | Cinq services locaux en fonctionnement. Migration PostgreSQL, administrateur, sessions, CSRF, génération OpenAPI, client TypeScript, build Next.js, tests Edge. | Workflow GitHub ajouté, exécution distante non vérifiée. Types générés partiels, modèles d’écran en partie manuels. |
| 2. Simulation | Enchaînement simulé dans les tests Django sur base de test séparée. Clé de lancement, lots rejoués, correction, expiration du bail, refus des écritures tardives et purge. | Profil de test fixe. Pas d’extraction générique sur une URL saisie. |
| 3. Campagne connectée | Lancement par Edge, qualification par l’agent Ubuntu, quatre fiches pour six pages distinctes en 6 min 35 s, dont deux publications arabes et deux françaises. La seconde campagne réutilise les plans sans Qwen. | Les champs sont extraits par un profil déterministe dédié aux sites fictifs. L’analyse valide que les pages figurent dans la synthèse. Elle ne génère pas un plan exploitable pour un site arbitraire. |
| 4. Fiabilité | Faute injectée après le retour du statut HTTP et avant la lecture du corps de l’accusé. La sortie de l’exécutant ferme le tunnel. Après reconnexion et expiration du bail, reprise ciblée. Quatre URL distinctes, une correction, trois fiches inchangées, aucun doublon. | La coupure teste la perte du corps de l’accusé, sans simuler une panne complète du serveur. La reprise demande une reconnexion. |
| 5. Calendrier | Tests de pause, horaires du Maroc, regroupement des règles, conflit manuel, non-rattrapage et clôture après revue. Un départ ponctuel réglé à 02 h 51, heure du Maroc, a été créé à 02 h 51 min 04 s et terminé à 02 h 51 min 09 s. Quatre fiches inchangées. Clôture anticipée de cette recette et suppression de la règle de test. | Fréquences ponctuelle, quotidienne et hebdomadaire. Édition par remplacement de règle. La fenêtre de revue est fixée à 15 minutes. |
| 6. Charge | Cinq paliers Scrapy contrôlés réussis sur Ubuntu. Mesures détaillées ci-dessous. | Le comportement de 100 sites externes reste à qualifier. |
| 7. Ouverture | Onglet Sources avec saisie, contrôle et archivage des URL. | Ingestion réelle désactivée. Aucun site réel préautorisé. |

## Contrôles exécutés

- Douze tests Django réussis sur PostgreSQL. Le schéma OpenAPI a été validé avec rejet des avertissements. Le code TypeScript a été compilé et le client régénéré.
- Le test Edge vérifie le refus de l’URL de boucle locale, puis l’enregistrement, la recherche, l’édition et l’archivage d’une URL fictive bilingue. Contrôle de l’absence de débordement horizontal à 390 pixels sur la liste archivée.
- Restauration de contrôle dans un conteneur PostgreSQL temporaire sans réseau. Les décomptes correspondent pour deux sources, quatre publications, une règle et une fiche de catalogue fictive. Les tables de tâches et campagnes sont absentes. Les contrôles portent sur une sélection de tables et les décomptes. Ils ne constituent pas un plan de sauvegarde complet. Après recette, le catalogue réel est vide et les quatre publications synthétiques restent consultables.

## Charge du collecteur seul

Le script `tests/bench.py` crée un serveur en boucle locale sur Ubuntu et distingue les sources par leur chemin. Il vérifie une valeur par page, avec une seule requête en vol. Le temps indiqué exclut la création du processus, le tunnel, Django, l’écriture PostgreSQL et Qwen. La mémoire est le maximum résident du processus de mesure.

| Sources simulées | Pages distinctes attendues et obtenues | Durée | Mémoire maximale en Kio |
|---:|---:|---:|---:|
| 2 | 100 | 0,24 s | 89 416 |
| 10 | 500 | 1,16 s | 90 516 |
| 25 | 1 250 | 2,84 s | 91 892 |
| 50 | 2 500 | 5,77 s | 94 256 |
| 100 | 5 000 | 11,14 s | 99 388 |

L’espace de swap disponible était identique au début et à la fin de chaque essai. Les pages sont minuscules, sans latence externe et sans délai de politesse. Le coût des vraies campagnes multisites reste à mesurer.

## Pilote multisite hors ligne du 30 décembre 2026

| Périmètre | Résultat |
|---|---|
| Moteur Django sans réseau | Deux passages identiques sur 18 domaines fictifs, 18 listes et 882 articles par passage. Titres, dates, ordre des liens et dédoublonnage vérifiés. |
| Portail local Next.js et Django | 18 fiches actives, 36 articles fictifs acceptés et 18 changements de structure rejetés. Catalogue, publications et règles identiques avant et après. |

Les six gabarits synthétiques couvrent les listes, cartes, tableaux et communiqués en français et arabe. Ils incluent des doublons, des éléments masqués et des dates ISO ou en chiffres arabes. Aucun gabarit ne reproduit un domaine réel. Les 900 pages par passage correspondent à 18 listes de 49 articles. Le moteur relit la liste pour chaque article. Les durées de 2,81 s et 1,49 s mesurent uniquement ce traitement en mémoire, sans Scrapy, Qwen ni transfert réseau.

Depuis PowerShell dans `Sc-hub`, avec les images Docker construites, rejouer le [banc de test](tests/pilot_samples.py). La seconde commande nécessite le portail local, 18 fiches actives bloquées et aucune campagne ou règle active.

```powershell
docker run --rm --network none --read-only -v "${PWD}/tests:/samples:ro" -v "${PWD}/backend:/app:ro" -e PYTHONPATH=/app sc-hub-api python /samples/pilot_samples.py
docker compose run --rm --no-deps tools python tests/pilot_samples.py --portal
```

**Décision** — La simulation est validée. Les sélecteurs propres aux 18 sites et leur compatibilité restent à vérifier sur des échantillons autorisés. Les contrôles du [lot 4 bis](validation-confidentialite.md) restent applicables.

## Conditions avant toute collecte réelle

1. Définir une identité SSH limitée et un compte de service Ubuntu, renouveler le secret de test divulgué antérieurement et valider une supervision du tunnel. La session du pilote reste temporaire.
2. Relier le catalogue au registre exécutable seulement après qualification, validation du trajet réseau, contrôles des destinations résolues, contre-vérification des redirections et vérification des droits par source. Étendre le profil à des plans versionnés, avec application réelle des limites par domaine.
3. Tester la résilience sur des cas de pages invalides, dérive de structure, réponses trop volumineuses, limitations de fréquence et changements de format. Ajouter des limites d’admission en fonction de la mémoire et de l’activité du swap.
4. Mesurer la chaîne entière avec une charge représentative, puis réviser les paramètres et la politique de sauvegarde. Conserver la séparation avec Africa-Chain.
