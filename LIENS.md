# Africa-Chain et SC-Hub

| Accès rapide | Utilité |
|---|---|
| [Africa-Chain](http://localhost:3000/fr) | Site public local |
| [SC-Hub](http://127.0.0.1:3170/) | Portail privé local, URL commune aux six onglets |
| [Wagtail](http://localhost:8000/cms/) | Édition et publication des contenus |
| [Django Admin](http://localhost:8000/admin/) | Administration de l’annuaire |
| [Mailpit](http://localhost:8025/) | E-mails de développement |
| [GitHub](https://github.com/lma-sctech/Africa-Chain) · [Actions](https://github.com/lma-sctech/Africa-Chain/actions) | Dépôt commun et contrôles automatisés |

## Africa-Chain

| Lien | Utilité |
|---|---|
| [Français](http://localhost:3000/fr) · [العربية](http://localhost:3000/ar) · [English](http://localhost:3000/en) | Accueil par langue |
| [Annuaire](http://localhost:3000/fr/annuaire) · [Recherche](http://localhost:3000/fr/recherche) | Organisations et recherche globale |
| [Inscription](http://localhost:3000/fr/compte/inscription) · [Connexion](http://localhost:3000/fr/compte/connexion) | Accès utilisateur |
| [Compte](http://localhost:3000/fr/compte) · [Profil](http://localhost:3000/fr/compte/profil) | Espace personnel |
| [Vérification](http://localhost:3000/fr/compte/verification) · [Mot de passe oublié](http://localhost:3000/fr/compte/mot-de-passe-oublie) | Validation et récupération du compte |
| [Santé Django](http://localhost:8000/health/) · [OpenAPI](http://localhost:8000/api/schema/) | Disponibilité et contrat de l’API |
| [Pages Wagtail](http://localhost:8000/api/v2/pages/) | Contenus publiés |
| [Organisations](http://localhost:8000/api/v1/directory/organizations/) · [Pays](http://localhost:8000/api/v1/directory/countries/) · [Taxonomies](http://localhost:8000/api/v1/directory/taxonomies/) | Données et filtres de l’annuaire |
| [Types](http://localhost:8000/api/v1/taxonomy/kinds/) · [Taxons](http://localhost:8000/api/v1/taxonomy/taxa/) | Référentiels de classification |
| [Guide](Public/README.md) · [Docker](Public/docker-compose.yml) | Démarrage et configuration |
| [Documentation](Public/Documentations/documentations-actualisées/README.md) · [Décisions](Public/Documentations/documentations-actualisées/04-decisions/adr/README.md) · [Audits](Public/audit/README.md) | Architecture et suivi technique |
| [Maquette V2](Public/Documentations/documentations-actualisées/07-prototypes/maquette-v2/index.html) | Prototype du site public |

## SC-Hub

| Lien | Utilité |
|---|---|
| [Portail](http://127.0.0.1:3170/) | Sources, campagnes, publications, planification et infrastructure |
| [Session](http://127.0.0.1:3170/api/v1/session) | État de la connexion |
| [Tableau de bord](http://127.0.0.1:3170/api/v1/dashboard) | Données du portail après connexion |
| [Catalogue](http://127.0.0.1:3170/api/v1/sources/catalogue) | Sources et blocages après connexion |
| [Infrastructure](http://127.0.0.1:3170/api/v1/infrastructure/status) | Santé Ubuntu, liaison et confidentialité après connexion |
| [Maquette interactive](Sc-hub/design.local/SC-Hub.html) | Six onglets hors ligne, données simulées |
| [Tableau](Sc-hub/design.local/tableau.png) · [Publications](Sc-hub/design.local/publications.png) · [Lecture arabe](Sc-hub/design.local/lecture-arabe.png) · [Mobile](Sc-hub/design.local/publications-mobile.png) | Aperçus des sources et de la lecture bilingue |
| [Vue d’ensemble](Sc-hub/design.local/synthese.png) · [Campagne](Sc-hub/design.local/campagne.png) · [Agenda](Sc-hub/design.local/agenda.png) · [Infrastructure](Sc-hub/design.local/infrastructure.png) | Aperçus de la maquette |
| [Classeur des sources](liste-des-sources-recette.xlsx) | Liste initiale de recette |
| [Guide](Sc-hub/README.md) · [Docker](Sc-hub/compose.yaml) · [Dockerisation](Sc-hub/dockerisation.md) | Installation et démarrage |
| [Cadrage](Sc-hub/rapport-cadrage-sc-hub.md) · [Plan de construction](Sc-hub/plan-construction-sc-hub.md) · [Validation](Sc-hub/validation.md) | Objectifs, étapes et recette |
| [Confidentialité](Sc-hub/plan-confidentialite.md) · [Contrôles](Sc-hub/validation-confidentialite.md) | Protection des flux de collecte |
| [Serveur SC-Hub-1](Public/Documentations/documentations-actualisées/08-integrations/sc-hub-1/README.md) · [Reprise VPN](Sc-hub/plan-reprise-vpn.md) | Administration Ubuntu et reconnexion SSH |
| [Machines Tailscale](https://login.tailscale.com/admin/machines) · [Accès](https://login.tailscale.com/admin/acls) | Appareils et règles du réseau privé |
