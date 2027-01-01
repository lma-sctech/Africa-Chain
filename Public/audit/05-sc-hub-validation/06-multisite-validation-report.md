# Étape 6 — Deux campagnes multisites réussies

**30 décembre 2026, UTC.** Les deux campagnes positives successives de la version retenue ont terminé avec le statut `discovery_completed`. Les scénarios d’erreur intercalés sont des tests à résultat négatif attendu.

| Mesure | Multi3 · copie candidate | Multi4 · fichier installé |
|---|---:|---:|
| Début | 01:12:14 | 01:24:30 |
| Fin | 01:19:27 | 01:31:56 |
| Temps écoulé, découverte comprise | 7 min 13 s | 7 min 25 s |
| Temps cumulé des appels Ollama | 420,22 s | 433,46 s |
| Sites avec état analyzed | 2/2 | 2/2 |
| URL distinctes avec réponse HTML 200 | 6/6 | 6/6 |
| Analyses individuelles complètes | 6/6 | 6/6 |
| Synthèses structurées valides | 2/2 | 2/2 |
| Appels du modèle HTTP 200 et fin stop | 8/8 | 8/8 |
| Titres, extraits et champs vérifiés | 6 de chaque | 6 de chaque |

Les six pages sont servies sur deux origines distinctes de boucle locale dans le conteneur isolé. Pour chaque site, l’accueil pointe vers les deux autres pages. Le spider réel suit les liens et respecte le fichier robots.txt. La requête au modèle est envoyée par l’agent sur l’hôte. Les données synthétiques sont indépendantes des pages historiques et des données Africa-Chain.

## Contenu de la dernière exécution

| Site fictif | Sujets restitués | Point contrôlé |
|---|---|---|
| AtlasFret | Transport régional de palettes, manutention sur quai, stockage frigorifique | Les trois titres sont présents et chaque champ retenu figure dans les observations de la page correspondante. |
| RevuePort | Journal des escales, ouverture du terminal solaire, chroniques du port | Les trois références sont présentes. Les dates d’événements inventées lors de multi2 ont disparu. |

Aucun marqueur de l’autre site n’a été retrouvé dans les rapports. Les quatre synthèses finales ont été contrôlées sur les sources. Les rôles restent des hypothèses. Par exemple, la page d’accueil du deuxième site est classée « présentation » dans une campagne et « indéterminé » dans l’autre. Un champ sélectionné appartient à la page mais ce contrôle ne prouve pas à lui seul qu’il restitue exactement l’extrait. Il n’y a pas eu d’extraction ciblée.

## Neuf scénarios validés

| Scénario | Résultat vérifié | Mode |
|---|---|---|
| 1. Deux sites valides | Deux états analyzed et bilan discovery_completed | Scrapy et Qwen réels |
| 2. Un site vide et un valide | discovery_partial, échec puis succès | Rejeu contrôlé |
| 3. Deux sites vides | discovery_failed, deux échecs | Rejeu contrôlé |
| 4. Doublon avec et sans barre finale | Rejet sans création de campagne | Gestionnaire réel |
| 5. URL avec protocole invalide | Rejet sans création de campagne | Gestionnaire réel |
| 6. HTTP 400 sur le premier site | discovery_partial, erreur identifiée et second site traité | Refus injecté, seconde analyse rejouée |
| 7. Expiration du délai | discovery_partial, erreur localisée et second site traité | Expiration simulée, seconde analyse rejouée |
| 8. Interruption avant la deuxième découverte | État JSON lisible, premier fichier conservé, deuxième site en cours | Interruption simulée sans arrêt de service |
| 9. Répétition indépendante | Nouvelle campagne complète et mêmes six titres | Scrapy et Qwen réels depuis le fichier installé |

Le scénario 8 confirme la conservation des résultats et le dernier état connu. Aucune reprise automatique après interruption n’est démontrée.

## Localisation des preuves

Sur Sc-hub, les sous-répertoires campaigns/multi3 et campaigns/multi4 contiennent les fichiers de campagne, les exports de découverte, les réponses individuelles, la décision structurée, les rapports texte et les métriques. Le fichier pages/synthesis.txt correspond à la décision JSON brute de Qwen. Le texte affiché à l’utilisateur se trouve dans analysis.txt. Les rapports suite3 et suite4 récapitulent les scénarios complémentaires.

[Mesures agrégées et résultats des assertions](evidence/verification.json). Les durées par appel sont en secondes. Le champ duration additionne les appels au modèle et exclut le démarrage de Scrapy.
