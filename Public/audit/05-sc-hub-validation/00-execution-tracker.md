# Suivi de la validation multisite SC-Hub-1

Les heures sont en UTC. Le lancement date du 29 décembre 2026. Chaque résultat concerne le banc de test de Sc-hub, indépendamment d’Africa-Chain.

| Étape | État | Preuve |
|---|---|---|
| 0 · Préparation | Réussie | 19 copies contrôlées et environnement isolé |
| 1 · Communication | Réussie | [3 réponses valides](01-connectivity-report.md) |
| 2 · Rejeu des entrées | Réussie | [3 pages et 90 candidats](02-historical-replay-report.md) |
| 3 · Analyse | Réussie | [Analyses individuelles](03-page-analysis-report.md) |
| 4 · Synthèse | Réussie après correction | [Contrôle de la troncature](04-synthesis-report.md) |
| 5 · Diagnostic | Passage avec réserve | [HTTP 400 non reproduit](05-http400-diagnostic.md) |
| 6 · Campagnes | Réussie | [Deux succès de suite et 9 scénarios validés](06-multisite-validation-report.md) |

Clôture le 30 décembre 2026. [Verdict final avec réserve](08-final-assessment.md). Les séries D1 à D4 décrivent des versions intermédiaires. D5 et D6 sont les deux relectures de la version retenue.

## État de départ

Python hôte 3.14.4, Docker 29.10.2, Compose 5.8.1. Avant chargement du modèle, 5 119 Mio de RAM disponibles sur 6 827 Mio et 32 Gio libres sur la partition du projet. Aucune utilisation du swap au premier relevé. Le modèle local occupait environ 3,32 Go sur disque.

Les sources de l’agent, le spider et les résultats historiques ont été copiés dans le répertoire réservé aux tests. Comparaison des empreintes SHA-256 des 19 fichiers après copie puis contrôle lors de l’étape 2. Les données métier historiques restent sur Sc-hub. Aucun lancement des scripts d’audit réseau ou appel aux sites d’origine.
