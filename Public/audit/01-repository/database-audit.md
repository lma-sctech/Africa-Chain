# Données et intégrité

Relevé statique du 29 décembre 2026. Le schéma décrit ici est celui des modèles, sans consultation de données.

| Relation | Propriété vérifiée dans backend/apps | Conséquence |
|---|---|---|
| Utilisateur → AccountProfile | accounts/models.py:7–29, un à un, cascade, courriel normalisé unique, état de vérification, empreinte et expiration | Profil et authentification liés. La suppression du compte supprime le profil |
| TaxonKind → Taxon → parent | taxonomy/models.py:32–105, protection, unicité catégorie/slug et catégorie/code non vide, index catégorie/activité/ordre | clean valide code pays et cycles. Une validation applicative ne démontre pas l’état des données importées |
| Organization → pays et taxons | directory/models.py:69–122, référence protégée et relations multiples, champs historiques conservés | Vérification de catégorie à renforcer (DB-01) |
| Organization → DirectoryListing | directory/models.py:124–163, un à un, cascade, full_clean à la sauvegarde | Publication conditionnée à la vérification, filtre renouvelé en lecture |
| DirectoryClaim → demandeur, organisation, réviseur | directory/models.py:165–208, unicité partielle sur les demandes en attente, réviseur nullable | La transaction et la gestion d’IntegrityError de la vue couvrent les doublons concurrents |
| Pages → classifications et image | cms/models.py:24–76 et 233–319, références multiples et SET_NULL pour la couverture | Base et fichiers doivent être restaurables ensemble |

15 migrations applicatives numérotées, dont core 1, accounts 1, taxonomy 2, directory 4 et cms 7. Les migrations directory 0003 et 0004 matérialisent la copie et la bascule. La migration cms 0007 introduit l’approbation. infra/postgres/init.sql demande unaccent et pg_trgm. État appliqué, index effectifs et statistiques inconnus.

Les listes de l’annuaire utilisent select_related, prefetch_related et distinct. Les icontains multi-champs et le tri sur nom nécessitent des mesures à volume représentatif avant toute décision d’indexation (PERF-01). Les courriels, preuves et notes de revue restent hors des livrables. Aucun export, migration ou accès SQL.
