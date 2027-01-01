# Africa-Chain — Rapport de contexte

**Situation au 29 décembre 2026** · Révision locale `f319a10` et documents de travail · Environnement de test Sc-hub

## 1. Finalité et stade du projet

Africa-Chain vise à réunir des informations logistiques sourcées pour les professionnels. Un lecteur doit pouvoir trouver une actualité, consulter une réglementation, retrouver sa source, comprendre un terme ou repérer un événement. Un annuaire doit compléter ce service avec des fiches d’organisations vérifiées, lorsque leur alimentation sera autorisée.

**Le socle de la V1 existe dans le dépôt. La prochaine étape est de valider les parcours de bout en bout en français, en anglais et en arabe avant toute collecte réelle pour Africa-Chain.** Le propriétaire situe Sc-hub en préproduction de test, encore en développement. La présence du site sur cette machine reste à confirmer. Aucune date de lancement n’est fixée dans le plan actif.

## 2. Ce que les utilisateurs pourront faire

| Public | Parcours prévu | État établi |
|---|---|---|
| Lecteur | Consulter les actualités, réglementations, ressources, événements et définitions. Rechercher un contenu ou une organisation. | Pages, recherche et API présentes. Le contenu disponible dans chaque langue reste à vérifier. |
| Membre | Créer un compte, vérifier son adresse, gérer son profil et suivre une revendication de fiche. | Parcours codés. Le courrier externe et le traitement des données personnelles attendent validation. |
| Responsable d’une organisation | Demander la gestion d’une fiche publiée. | Soumission réservée à un membre vérifié et revue administrative prévue. Les revendications et la publication des fiches sont désactivées par défaut dans le Compose local. |
| Rédaction | Saisir un contenu, renseigner sa provenance, prévisualiser un brouillon et le soumettre. | Wagtail dispose de types de pages et d’un circuit d’approbation. La tâche d’approbation empêche l’auteur de la soumission de la valider lui-même. Les rôles effectivement déployés restent à contrôler. |

Le [plan directeur, § 3](../Documentations/documentations-actualisées/05-suivi/PLAN_CONTINUITE_UI_SOCLE_BACKEND.md) rapporte des essais locaux du 10 décembre sur l’accueil, la recherche et l’annuaire en français et en arabe, à trois largeurs d’écran. Ces essais portaient sur la version de travail du jour. L’audit du 29 décembre a vérifié la présence de 171 clés d’interface communes aux trois langues. La qualité des traductions, l’affichage de droite à gauche et les parcours complets restent à valider sur la version candidate.

## 3. Comment les composants s’articulent

Le dépôt Africa-Chain regroupe deux applications. **Next.js et React** présentent le site et les formulaires. **Django et Wagtail** gèrent les comptes, l’annuaire, le classement des contenus et le travail éditorial. L’interface consulte deux API complémentaires.

| Flux | Chemin dans le projet | Fonction |
|---|---|---|
| Lecture éditoriale | Wagtail → API v2 → Next.js | Pages publiées, rubriques et recherche. L’aperçu des brouillons suit une route séparée. |
| Services aux membres | Formulaires Next.js → relais serveur → API DRF v1 | Sessions, profils, annuaire et revendications. Le contrat est décrit dans OpenAPI. |
| Données et traitements | Django → PostgreSQL, Celery → Redis | Persistance et infrastructure de tâches différées. Aucune tâche métier d’import SC-Hub identifiée dans le dépôt. |

Le [Compose local](../docker-compose.yml) inclut aussi Mailpit pour les essais de courrier. Le [workflow GitHub](../.github/workflows/ci.yml) prévoit les contrôles qualité et la publication des images sur la branche principale. Il ne décrit pas leur déploiement sur Sc-hub.

## 4. Rôle de Sc-hub et de SC-Hub-1

**Sc-hub** désigne la machine de test. **SC-Hub-1** désigne le projet de collecte trouvé sur cette machine. **Africa-Chain** reste responsable de la décision éditoriale et de la publication.

Le propriétaire confirme que SC-Hub-1 est encore en phase d’essai autonome. Le raccordement à Africa-Chain est différé. Après [l’échec historique](02-infrastructure/derniers-tests-sc-hub.md), les [deux campagnes du 30 décembre](05-sc-hub-validation/08-final-assessment.md) ont réussi sur deux sites synthétiques. La cause du HTTP 400 historique reste ouverte.

Le relevé SSH confirme quatre manifestes de collecte et de réseau dans SC-Hub-1. Un autre manifeste sous `/opt/infrastructure` déclare PostgreSQL, Redis et RustFS. Huit conteneurs tournaient lors du dernier relevé. Seule la passerelle Tor a pu être identifiée en détail. Le répertoire `/opt/africa-chain` était vide. Ces observations ne permettent pas d’attribuer une base ou un stockage à Africa-Chain, ni de conclure que le site est absent de la machine.

La [passerelle proposée](../Documentations/documentations-actualisées/08-integrations/sc-hub-1/README.md) prévoit un échange par API authentifiée. Par exemple, une actualité collectée arriverait dans une boîte de réception éditoriale. Un réviseur vérifierait la source, les droits et le classement avant de créer un brouillon Wagtail. La rédaction déciderait ensuite de la publication. Aucun accès direct à la base Africa-Chain n’est prévu pour le collecteur.

**Cette passerelle reste au stade de la conception.** Le [routage Django](../backend/config/urls.py) ne déclare aucune route d’import correspondante. La présence de Scrapy sur le serveur ne vaut pas autorisation de collecte pour Africa-Chain.

## 5. Décisions qui conditionnent la V1

| Décision | Conséquence immédiate |
|---|---|
| Marché initial et publics prioritaires | Le Maroc reste une hypothèse. Le plan signale une activation antérieure du code pays MA, à vérifier dans l’environnement cible. Maintenir des parcours génériques tant que les publics prioritaires restent ouverts. |
| Sources, droits et conservation | Définir les sources autorisées, les usages permis, les durées de conservation et la procédure de retrait avant toute collecte réelle. |
| Capacité éditoriale | Confirmer qui rédige, traduit, valide et maintient les fiches avant d’annoncer une cadence de publication. |
| Exploitation | Choisir l’hébergement, le domaine et le prestataire de courrier. Valider la politique de données personnelles et démontrer la restauration de la base et des médias. |

La newsletter et la mesure d’audience dépendent de décisions distinctes. L’IA et le score public font encore l’objet de propositions. Les appels d’offres, la cartographie et la bourse de fret figurent parmi les évolutions postérieures à la V1.

## 6. Prochain jalon recommandé

Organiser une **recette de la V1 sur une révision identifiée** avec des données de test isolées. Le scénario le plus utile relie la rédaction à la lecture publique.

1. Identifier les images du frontend et du backend, leur révision, leurs services de données et l’adresse de recette.
2. Créer un brouillon de test sourcé, vérifier son absence dans la recherche publique, puis faire valider sa publication par une seconde personne.
3. Retrouver le contenu publié dans sa langue et tester les états vides, erreurs, liens, navigation mobile, clavier et affichage arabe.
4. Vérifier en parallèle le parcours de compte lors d’une panne de courrier et l’isolation des revendications entre membres.
5. Consigner les résultats par révision et faire valider les parcours par le responsable produit. La décision d’autoriser les sources et la collecte intervient séparément.

Ce scénario est proposé pour la prochaine recette. Il n’a pas été exécuté pendant la rédaction de ce rapport.

## Références pour la reprise

- [Ligne directrice produit](../Documentations/documentations-actualisées/01-produit/ligne-directrice.md) et [registre des décisions](../Documentations/documentations-actualisées/04-decisions/adr/README.md)
- [Architecture du dépôt](01-repository/architecture.md), [inventaire fonctionnel](01-repository/functional-inventory.md) et [contrat Wagtail](../Documentations/documentations-actualisées/03-contrats/api-wagtail-headless.md)
- [Preuves SSH, dont le dernier relevé D3](evidence/infrastructure/observations.md) et [étude de SC-Hub-1](02-infrastructure/sc-hub.md)
- [Constats techniques](04-risks-and-recommendations/critical-findings.md) et [priorités de l’audit](04-risks-and-recommendations/roadmap.md)
