# Passerelle SC-Hub-1 → Africa-Chain

**Statut : conception documentaire, non implémentée.** Audit du dépôt sur la branche **step2/access-hardening**, commit **f319a10**, le 17 décembre 2026. Le contrat ci-dessous est une proposition à arbitrer ; aucune route **/api/integrations/v1/**, authentification interservices ou file d’importation n’existe actuellement.

## Objectif et règle de séparation

SC-Hub-1 collecte, extrait et conserve ses données opérationnelles dans sa propre application et sa propre base. Africa-Chain reçoit uniquement les informations nécessaires au traitement éditorial, décide de leur réutilisation, les enrichit dans son CMS et garde la décision de publication. Les deux systèmes communiquent par API REST versionnée et authentifiée. SC-Hub-1 ne reçoit aucun accès SQL, identifiant PostgreSQL, tunnel ou privilège sur la base Africa-Chain.

La première évolution recommandée est une **boîte de réception éditoriale** distincte de NewsPage. L’API enregistre une version entrante non publiée. Un réviseur contrôle provenance, droits et classification ; l’équipe crée ensuite un brouillon Wagtail à relire. La réception ou l’acceptation technique ne publie jamais un article.

## Statut des informations

- **Actuel / vérifié** : constaté dans le code ou la configuration du dépôt référencés dans [l’état des lieux](01-etat-des-lieux-africa-chain.md).
- **Proposé** : contrat, modèle ou contrôle à construire ; ne pas le traiter comme utilisable par SC-Hub-1.
- **À décider** : arbitrage produit, sécurité, éditorial ou juridique requis avant implémentation.

Les preuves portent sur le code versionné, pas sur une base de production ou une configuration d’hébergement non fournie. L’état détaillé des modèles, endpoints et limites est dans [01](01-etat-des-lieux-africa-chain.md). Les contrats proposés sont dans [02](02-contrat-integration-sc-hub.md), le mapping dans [03](03-mapping-donnees-taxonomies.md), l’architecture de sécurité dans [04](04-securite-et-architecture.md) et le plan par priorité dans [05](05-plan-implementation.md). Le [guide de l’agent SC-Hub-1](06-guide-agent-sc-hub.md) fournit les règles au client intégrateur.

## Livrables

| Fichier | Contenu |
| --- | --- |
| [01 — État des lieux](01-etat-des-lieux-africa-chain.md) | Architecture, modèles Wagtail, API réellement existantes, taxonomies et lacunes constatées. |
| [02 — Contrat d’intégration](02-contrat-integration-sc-hub.md) | Payload, endpoints futurs, réponses, idempotence et états de traitement. |
| [03 — Mapping données et taxonomies](03-mapping-donnees-taxonomies.md) | Correspondance entre collecte, contrat, modèles existants et stockage à envisager. |
| [04 — Sécurité et architecture](04-securite-et-architecture.md) | Authentification proposée, frontières, contrôle des fichiers, reprise et audit. |
| [05 — Plan d’implémentation](05-plan-implementation.md) | Jalons priorisés, dépendances, critères d’acceptation et décisions à lever. |
| [06 — Guide agent SC-Hub-1](06-guide-agent-sc-hub.md) | Instructions directement exploitables par l’agent qui développera le client. |
| [Schéma article](schemas/article-import.schema.json) | JSON Schema proposé pour une version d’article importée. |
| [Schéma réponse](schemas/integration-response.schema.json) | JSON Schema proposé pour les accusés et états d’intégration. |

## Décisions indispensables avant le développement

1. SC-Hub-1 sera-t-il un service serveur confidentiel ou une application de bureau utilisée localement ? Un secret interservices ne peut pas être protégé s’il est embarqué dans une application distribuée.
2. Quelles sources et quels droits autorisent l’envoi du texte intégral, sa conservation, sa transformation et sa republication ? Sans preuve validée, l’intégration doit refuser le corps complet et aucun contenu ne peut être publié.
3. Le lot initial accepte-t-il seulement le français, l’anglais et l’arabe, seuls codes configurés dans Wagtail, ou prévoit-il une traduction éditoriale pour les autres langues ?
4. Qui assume les rôles de « réviseur de l’import », « rédacteur » et « éditeur-publicateur » ? L’état de revue ne doit pas être confondu avec le workflow CMS déjà défini.
5. Quelle taille maximale, fréquence, rétention, résidence des fichiers et politique de purge sont autorisées ? Les limites de proposition ne sont pas des capacités observées.

## Sources de code principales

- [Modèles CMS](../../../../backend/apps/cms/models.py), [API Wagtail](../../../../backend/config/api.py) et [routes](../../../../backend/config/urls.py).
- [Modèles annuaire](../../../../backend/apps/directory/models.py), [sérialiseurs](../../../../backend/apps/directory/api_serializers.py), [vues](../../../../backend/apps/directory/api_views.py) et [routes](../../../../backend/apps/directory/api_urls.py).
- [Taxonomies](../../../../backend/apps/taxonomy/models.py), [migration des catégories initiales](../../../../backend/apps/taxonomy/migrations/0002_seed_taxon_kinds.py) et [configuration](../../../../backend/config/settings.py).
- [Dépendances backend](../../../../backend/requirements.txt), [dépendances frontend](../../../../frontend/package.json), [Compose local](../../../../docker-compose.yml) et [image backend](../../../../backend/Dockerfile).
