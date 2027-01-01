# Contrôles locaux du 29 décembre 2026

- Get-Location et git rev-parse --short HEAD ont confirmé la racine Africa-Chain et f319a10. git --no-optional-locks status --short a montré un sommaire documentaire modifié et deux arbres documentaires non suivis avant intervention.
- git ls-files a compté 224 entrées. git ls-files -co --exclude-standard -z a fourni 234 chemins avant création d’audit. Les répertoires ignorés, métadonnées Git, sorties générées et caches sont exclus. Le recensement inclut les ressources de prototype, sans évaluation graphique.
- Python 3.12.10 avec -B, ast.parse et ast.walk sur 71 fichiers .py. Aucune erreur syntaxique. Comptage des noms de fonctions commençant par test_ et comparaison des corps AST des fonctions hors tests couvrant six lignes ou plus. Les métriques de longueur incluent les lignes intermédiaires.
- Lecture JSON du verrou npm et rapprochement par nom des dépendances directes. Comparaison récursive des chemins de clés des trois catalogues. 171 par langue et 171 communs. Inventaire des fichiers page.tsx et route.ts et extraction des opérations du schéma versionné.
- Recherches rg ciblées sur les déclarations et appels, contrôles des chemins DRF et des noms de tests cités par le contrat Wagtail. Lecture manuelle des parties pertinentes des modèles, vues, sérialiseurs, permissions, composants, clients, CI et documentation. L’inventaire exhaustif des chemins ne signifie pas une revue ligne à ligne de tous les fichiers.
- Aucun lancement de Compose, de script du projet, de tests créant une base, de build ou de synchronisation de dépendances. Les versions et paramètres constatés décrivent les fichiers présents.

Les annexes textuelles contiennent uniquement des chemins et tailles, symboles Python, routes et versions déclarées. Les valeurs de configuration privée sont exclues.
