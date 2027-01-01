# SC-Hub-1 · Validation indépendante du 29 au 30 décembre 2026

Ce dossier conserve les résultats expurgés d’une campagne de tests sur Sc-hub. Les requêtes de génération passent uniquement par l’instance locale d’Ollama. Les essais HTTP de Scrapy ciblent deux sites synthétiques sur la boucle locale d’un conteneur temporaire. Aucune collecte sur les sites d’origine, aucune liaison avec Africa-Chain et aucune publication de contenu.

## Lecture des preuves

**[Bilan final — Validé avec réserve](08-final-assessment.md)** · [Campagnes et neuf scénarios](06-multisite-validation-report.md) · [Correctifs et sauvegarde](07-corrections-and-regressions.md) · [Métriques JSON](evidence/verification.json)

- [Progression et environnement](00-execution-tracker.md)
- [Communication](01-connectivity-report.md) et [contrôle des entrées](02-historical-replay-report.md)
- [Analyse des pages](03-page-analysis-report.md) et [première synthèse corrigée](04-synthesis-report.md)
- [Matrice de diagnostic](05-http400-diagnostic.md)

## Banc distant

Le répertoire de travail est `~/sc-hub-1/tests/validation-multisite/`. Les scripts Python restent sur la machine de test. Les dossiers backups et fixtures/historical contiennent des copies privées. Le dossier project contient le spider copié, son projet Scrapy et le programme temporaire qui dessert les deux sites du dossier sites. Le répertoire exchange sert au dépôt de demandes limitées à ces deux sites et à la restitution des résultats.

Le banc remplace dans la copie chargée en mémoire l’appel habituel au conteneur de collecte par un envoi au conteneur de test. Le spider site_discovery, le fichier exporté, sa relecture, le gestionnaire de campagnes, le compactage et les appels de modèle restent réels pour les campagnes positives. Les scénarios de panne utilisent des réponses contrôlées ou rejouées. Le test ne valide ni le trajet réseau habituel de collecte ni le fonctionnement des sites d’origine.

Les sous-dossiers de diagnostics distinguent les essais historiques, les contrôles de réponses et les erreurs simulées. Chaque campagne est enregistrée sous campaigns avec un identifiant distinct. Le dossier reports contient les bilans du banc. Les durées d’inférence sont des mesures ponctuelles sensibles au cache et à la mémoire disponible.

## Limite fonctionnelle

L’état discovery_completed porte sur la découverte et l’analyse. L’exécution d’un plan d’extraction, la persistance métier, l’intégration au CMS et la validation des droits de réutilisation sont hors de cet essai.
