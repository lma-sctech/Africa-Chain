# Contrats et flux HTTP

Relevé du 29 décembre 2026 dans backend/config/urls.py et [liste des opérations](../evidence/repository/routes.txt). Les 15 chemins DRF du fichier OpenAPI correspondent à 18 opérations. Les routes Wagtail sont exclues par config/openapi.py et documentées séparément.

| Famille | Lecture de l’implémentation | Contrat ou contrôle |
|---|---|---|
| /api/v1/accounts/ | csrf, register, session POST/DELETE, me GET/PATCH, envoi et confirmation de vérification et de réinitialisation | apps/accounts/api_urls.py, api_views.py et api_serializers.py. Actions sous indicateur, profil authentifié, langue limitée, validation Django des mots de passe |
| /api/v1/directory/ | organizations, détail par slug, countries, taxonomies | api_views.py:36–156. Liste par 24, plafond 100. Recherche q et filtres country, taxonomy et term. Fiches publiées, organisation vérifiée, pays actif. Fonction fermée donnant un ensemble vide |
| claims/ sous directory | GET limité au demandeur, POST réservé au membre vérifié | api_views.py:159–242 et accounts/permissions.py. Fermeture 503 pour le membre, conflit 409, création 201. Les notes de revue ne figurent pas dans DirectoryClaimSerializer |
| /api/v1/taxonomy/ | kinds et taxa en lecture publique, langue explicite ou Accept-Language, repli français | apps/taxonomy/api_views.py. 50 par page pour taxa, plafond 100. active accepte aussi les termes inactifs d’une catégorie active. Paramètres manquants dans OpenAPI (API-01) |
| /api/v2/pages/ | Collections publiques et détails, locale, type, slug, recherche, limite et décalage | config/api.py:14–44 et cms/api_filters.py. upcoming vérifié pour EventPage, dates absentes en fin du tri spécifié, filtres de taxons sur type unique. Plafond 100 |
| /api/v2/page_preview/ | Recherche de révision par type et jeton, erreur de validation si incomplet et 404 si inconnu | config/api.py:46–80 et cms/tests.py:542. Cache et durée de vie effectifs non testés |

Le relais Next limite les méthodes et chemins de compte, ainsi que les paramètres de pagination des demandes. Il transmet les cookies de réponse et traite une panne amont par 502. Les lectures serveur utilisent aussi des clients manuels. Les 11 noms de tests Django cités par 03-contrats/api-wagtail-headless.md ont été retrouvés dans cms/tests.py. Leur présence seule ne valide pas le contrat en exécution.
