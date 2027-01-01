# Étape 5 — Diagnostic du HTTP 400

**Passage à la campagne multisite avec réserve.** Les deux relectures de la version candidate sont valides et un refus HTTP 400 simulé a été correctement localisé. La cause du refus de décembre reste ouverte. Les réponses observées n’établissent aucun lien causal entre ce refus, la taille de la requête et la limite de génération.

| Cas | Requête ou version | Résultat |
|---|---|---|
| A | Message minimal, plafond 512 | HTTP 200, 18 tokens en entrée et 2 en sortie, fin stop en 2,09 s |
| B | Ancienne version groupée, trois pages | 20 980 caractères compactés dépassent le plafond applicatif de 12 000. Aucun appel HTTP effectué |
| C | Sauvegarde page par page, plafond 512 | Première page HTTP 200, 2 677 tokens en entrée et 512 générés, fin length en 172,88 s. Arrêt du cas au premier résultat tronqué |
| D initial | Page par page, plafond 2 048 | Trois pages complètes et synthèse tronquée à 4 096 tokens de contexte. HTTP 200 sur les quatre appels |
| D1 corrigé | Même modèle et paramètres, consignes concises, validation des réponses | 4/4, fin stop, 257,09 s cumulées |
| D2 corrigé | Second passage sur les trois pages initiales | 4/4, fin stop, 162,34 s cumulées |
| Erreur injectée | Réponse 1 conservée et HTTP 400 local sur la page 2 | Refus signalé avec numéro de page et motif, aucune synthèse invalide |

Le second passage du 30 décembre à 00:12:45 UTC donne 72, 65 et 87 tokens de sortie par page. La synthèse utilise 570 tokens d’entrée et 125 de sortie. Chaque analyse reprend le titre de sa page et aucun titre étranger. Les trois sources sont représentées par des termes spécifiques dans la synthèse, avec reformulations des titres. Les deux séries contiennent des réserves et un plan. Aucun téléchargement externe.

## Limite du diagnostic

Après les ajustements de fidélité des synthèses, le contrôle a été répété sur les versions suivantes. Les deux dernières relectures D5 et D6 du 30 décembre sur la version installée comptent quatre fins normales chacune. Les durées cumulées des appels atteignent respectivement 698,27 s et 148,56 s. Le premier passage inclut le traitement de longues entrées après libération du modèle, le second bénéficie potentiellement du cache. Le contrôle supplémentaire du 400 injecté a réussi. Voir les [mesures détaillées](evidence/verification.json).

La trace historique se résume à un code 400 sans corps détaillé. La sauvegarde antérieure à l’analyse par page ne prouve pas quel code s’exécutait alors. Les tests montrent deux modes d’échec distincts, le blocage local et la troncature après HTTP 200. Le 400 injecté confirme la capacité de diagnostic de la version candidate, sans reproduire la cause historique.

Les détails sont conservés sur Sc-hub dans reports/matrix-A.json, reports/matrix-B.json et les sous-répertoires matrix-C, baseline, D1, D2 et simulated400 de diagnostics. Les données sources et réponses historiques restent sur place.
