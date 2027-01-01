# SC-Hub-1 — Derniers essais retrouvés

**Mise à jour du 30 décembre** — Ce relevé historique précède la [validation multisite sur données de test](../05-sc-hub-validation/08-final-assessment.md). La copie corrigée de l’agent a depuis été installée et testée sur Sc-hub.

**Relecture SSH du 29 décembre 2026, heures UTC.** SC-Hub-1 est encore en phase d’essai autonome selon le propriétaire. Aucun lien avec Africa-Chain à activer à ce stade. La vérification a porté sur les fichiers accessibles de `~/sc-hub-1`, les sauvegardes du code, les rapports et les traces de commandes du projet. Aucun test, appel au modèle ou parcours de collecte n’a été relancé.

## Point de reprise

La dernière campagne enregistrée a échoué sur deux sites pour des raisons différentes. L’agent a ensuite été modifié pour analyser les pages séparément avant de générer une synthèse. Le dernier audit réseau a sauté le contrôle HTTP de Scrapy vers Ollama. **Aucun résultat retrouvé ne démontre que la nouvelle version termine une campagne.**

## 1. Dernier contrôle daté, le 29 décembre à 21 h 45

Le rapport `network-privacy/audit/audit-network-privacy-20261229-214513.txt` indique **131 contrôles réussis, 2 avertissements et 1 échec** dans sa synthèse, lignes 198 à 207. Verdict du script, « NON CONFORME ».

- **Échec, ligne 99** — Le contrôle des réseaux de `proxy-monitor` rejette le rattachement observé à `tor-app`. Cela établit un écart au critère du script. La configuration attendue reste à confronter à l’architecture de test retenue.
- **Avertissements, lignes 82 et 169 à 172** — Le rapport compte 1 512 lignes de niveau avertissement et signale une écoute non locale au-delà de SSH. L’extrait liste UDP 546 et les deux écoutes SSH. Il ne démontre pas une exposition publique du site.
- **Contrôles ignorés, lignes 41, 86, 127 et 165** — Le mode rapide a omis le test HTTP Scrapy vers Ollama, les essais fonctionnels Tor, les tests de fuite et les essais fonctionnels de `scrapy-tor`.

Le rapport global `audit-report-20261229-214510.txt` reprend le même contrôle réseau. Les résultats ne se cumulent pas. Ses lignes 105 à 121 montrent également quatre refus d’accès Docker pendant cet audit. Le [relevé ultérieur D3](../evidence/infrastructure/observations.md) a pu compter les conteneurs avec sudo, sans valider le fonctionnement de l’agent.

## 2. Dernière campagne multisite conservée

Création le **20 décembre à 23:59:46 UTC**, dernière écriture le **21 décembre à 00:03:08 UTC**. État enregistré dans `scrapy/project/crawler/campaigns/*/campaign.json` — `discovery_failed`, zéro site analysé sur deux.

| Étape | Site 01 | Site 02 |
|---|---|---|
| Découverte | Tableau vide dans `sites/site-01/discovery.json` | Trois pages HTTP 200 dans `sites/site-02/discovery.json`, 30 candidats de structure par page |
| Erreur enregistrée | Aucune page exploitable découverte | HTTP 400 Bad Request |
| Interprétation | La découverte n’a produit aucune page à analyser. Cause inconnue. | La récupération des pages a fonctionné. Le refus est compatible avec l’appel suivant à Ollama. La réponse détaillée manque pour confirmer la cause. |

Le code de `scrapy/sc-hub-agent.py` appelle la découverte puis l’analyse dans `run_campaign` (lignes 470 à 495). Le même gestionnaire d’erreurs couvre les deux étapes. Le statut global ne signifie donc pas que la découverte a échoué sur les deux sites.

## 3. Changements après la campagne, le 21 décembre

| Heure UTC | Preuve | Interprétation |
|---|---|---|
| 00:38:28 | Sauvegarde `scrapy/sc-hub-agent.py.bak-page-analysis` comparée au fichier actuel | L’agent actuel appelle Qwen page par page, puis demande une synthèse (lignes 357 et 398). |
| 01:03:15 | Comparaison de `scrapy/sc-hub-agent.py.bak-num-predict` avec le fichier actuel | Une seule ligne diffère. Le plafond de génération `num_predict` passe de 512 à 2 048, ligne 268. Ce changement ne prouve pas la résolution du HTTP 400. |

L’historique filtré des commandes du projet se termine par des vérifications `py_compile` de l’agent. Les codes de retour et les heures de ces commandes ne sont pas disponibles. Les commandes saisies dans l’interface interactive de l’agent et leurs sorties à l’écran ne sont pas nécessairement conservées. La version exacte exécutée pendant la campagne n’est pas certifiée.

## 4. Essais précédents avec sorties exploitables

Chemins relatifs à `scrapy/project/crawler/`. Les heures ci-dessous sont celles des dernières écritures des fichiers.

| Date UTC | Fichiers | Résultat constaté |
|---|---|---|
| 19 déc. 23:09 et 20 déc. 00:31 | `quotes.json`, `quotes-tor.json` | 100 entrées et 100 textes distincts dans chaque fichier. Le nom du fichier ne certifie pas le trajet réseau. |
| 20 déc. 17:50, 18:12 et 21:54 | `targeted-test.json`, `targeted-debug.json`, `targeted-final-test.json` | Premier fichier vide de résultats, puis deux listes identiques de 10 textes distincts avec auteur et étiquettes. Une seule URL source représentée. La pagination sur deux pages reste à démontrer. |
| 20 déc. 22:42 à 22:55 | `discovery-structure-test.json`, `discovery-ranking-test.json`, `discovery-meta-test.json`, `discovery-meta-final.json` | Trois pages HTTP 200 par fichier. Les nombres de candidats évoluent de 11/7/7 à 8/3/3 puis 7/3/3. La pertinence des sélections n’a pas été évaluée. |

## 5. Prochaine validation proposée

1. Rejouer hors collecte l’analyse des trois pages déjà disponibles du site 02 avec la version actuelle. Vérifier séparément la réponse par page et la synthèse. En cas d’erreur, conserver uniquement le statut et le motif expurgé.
2. Tester le traitement d’un résultat vide comme celui du site 01 sur une fixture contrôlée. Vérifier que le diagnostic précise l’étape et qu’une autre entrée valide poursuit son traitement.
3. Valider une campagne de bout en bout sur des données d’essai autorisées, avec une sortie d’analyse enregistrée pour chaque site attendu et un statut global cohérent. Consigner également les tests ignorés par le dernier audit rapide.

Ces étapes concernent SC-Hub-1 seul. L’intégration Africa-Chain demeure différée.
