# Backend Django et Wagtail

Examen statique du 29 décembre 2026. Chemins relatifs à backend/. [Index des classes et fonctions](../evidence/repository/python.txt).

| Domaine | Implémentation examinée | Limite |
|---|---|---|
| core | Migration des extensions, tests de présence, configuration partagée dans config | health dans config/urls.py renvoie une constante, voir OPS-02 |
| cms | StandardPage, NewsPage, RegulationPage, ResourcePage, GlossaryPage et EventPage, mixins de classement, champs API et recherche dans apps/cms/models.py | Contenu réel et droits déployés inconnus |
| accounts | Inscription atomique avec utilisateur inactif, validation de courriel, session, profil et réinitialisation dans api_views.py | Envoi synchrone, voir APP-01 |
| directory | Organisation, fiche publique, demande et revue administrative dans models.py, admin.py et api_views.py | Ouverture pilotée par configuration |
| taxonomy | Catégories, hiérarchie, libellés traduits et administration dans models.py, admin.py, api_serializers.py | Transition des relations historiques en cours dans le modèle |

## Publication et fichiers

La commande cms/management/commands/configure_access_roles.py:28–109 configure les groupes et les droits dans une transaction, remplace certaines permissions et associe un workflow à l’arbre. access_role_signals.py contrôle le cumul des rôles. DistinctSubmitterApprovalTask retire les actions au demandeur et refuse son intervention dans on_action. La présence de la commande ne prouve pas son exécution sur le serveur.

NewsPage expose une rendition 1200 × 675, crédit et texte alternatif. clean impose ce dernier avec une couverture. WhiteNoise intervient pour les statiques. config/urls.py ne sert MEDIA_URL directement qu’en mode DEBUG. Les droits d’écriture, limites d’envoi et le stockage durable hors développement restent à établir (OPS-01).

## Exécution et tests

config/celery.py initialise Celery. config/settings.py:176–181 sélectionne Redis et DatabaseScheduler. Le Compose local combine worker et Beat avec un enfant. Aucune déclaration @shared_task ou @app.task repérée dans les sources métier. Les dépendances peuvent fournir leurs propres tâches.

52 définitions test_ relevées par AST dans les cinq apps, dont 23 CMS, 17 annuaire, 5 comptes, 4 taxonomie et 3 core. Les tests CMS couvrent notamment les rôles, la séparation brouillon/public et le tri. Les tests annuaire visent les doublons et l’isolation de l’historique. Aucun résultat d’exécution ni taux de couverture déduit.
