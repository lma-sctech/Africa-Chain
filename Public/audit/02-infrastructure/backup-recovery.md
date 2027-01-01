# Sauvegarde et reprise

B1 ne montre qu’un minuteur de sauvegarde de la base des paquets système dans les motifs recherchés. Aucun fichier au nom du projet visible au premier niveau de /var/backups. Les tâches privées, volumes, éventuelles copies distantes et politiques de rétention ne sont pas couverts. Aucun dump lu ou produit.

Le volume postgres_data du Compose local assure une persistance déclarée. Les médias dépendent du répertoire configuré dans backend/config/settings.py:108–111. Le plan 05-suivi/PLAN_CONTINUITE_UI_SOCLE_BACKEND.md conserve la préparation de l’exploitation parmi les travaux de lancement.

OPS-01 reste ouvert. Les preuves attendues sont la date du dernier succès par jeu de données, la rétention, la protection et l’indépendance de la copie, puis un compte rendu de restauration isolée avec durée et perte de données mesurées. Aucun exercice de restauration n’a été lancé.

[Preuves SSH filtrées du 29 décembre 2026](../evidence/infrastructure/observations.md) · [Registre](../04-risks-and-recommendations/critical-findings.md)


Le [complément SC-Hub-1](sc-hub.md) précise les quatre services déclarés dans les fichiers distants, les huit unités de portée Docker et les limites de leur attribution.
