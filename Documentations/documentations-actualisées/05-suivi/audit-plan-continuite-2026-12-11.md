# Audit du plan de continuité — 11 décembre 2026

**Statut : historique / remplacé pour le cadrage produit.** Cet audit décrit l’état vérifié le 11 décembre 2026. Ses questions sur le marché Q-01 et l’intégration de la collecte sont résolues par les décisions du 16 décembre 2026 et l’[ADR 0018](../04-decisions/adr/0018-frontiere-projet-collecte.md). Ne pas utiliser ses recommandations comme tâches actuelles ; conserver le document uniquement comme preuve datée de l’audit.

> **Mise à jour après l’audit initial :** le tableau ci-dessous conserve l’état constaté avant le lot d’implémentation décrit dans la section « Avancement du lot d’implémentation » à la fin du document. Pour l’état courant du worktree, lire cette mise à jour ; les constats historiques ne décrivent pas les fichiers modifiés depuis.

## Conclusion

**Le plan n’est pas entièrement réalisé.** Le socle technique, les parcours publics principaux, les garde-fous de l’annuaire et les contrôles logiciels sont présents et vérifiés localement. Les étapes A à D restent partielles ; la porte E (acceptation UI/API avant collecte) n’est pas validée. F, G et H ne sont pas implémentées, ce qui est cohérent avec leurs prérequis encore ouverts.

En l’état, le projet peut être décrit comme un **socle de phase 1 avancé**, mais pas comme une phase 1 terminée, une sortie UI/API acceptée, ni une version prête au lancement. Le plan de référence est [`PLAN_CONTINUITE_UI_SOCLE_BACKEND.md`](PLAN_CONTINUITE_UI_SOCLE_BACKEND.md).

## Périmètre et limites de preuve

Les contrôles ci-dessous portent sur le snapshot local audité le 11 décembre 2026, avant le renommage et le commit initial du dépôt Africa-Chain. Ils ne décrivent pas la CI ni l’état Git actuels et n’ont pas été rejoués après le renommage.

Les vérifications de rendu visuel, de traduction par des personnes compétentes, d’accessibilité avec technologies d’assistance, d’acceptation par le porteur et d’exploitation réelle nécessitent une validation humaine ou un environnement non présent dans le dépôt.

## Vérifications automatisées sur le worktree

| Contrôle | Résultat |
|---|---|
| Stack Docker locale | Backend, PostgreSQL, Redis et Mailpit `healthy`; frontend et worker démarrés. |
| Ruff | `ruff check .` réussi ; `ruff format --check .` réussi (55 fichiers). |
| Typage backend | `mypy config apps` réussi (54 fichiers). |
| Migrations et backend | `makemigrations --check --dry-run` : aucune migration manquante ; `pytest` : **38 tests passés**, avec 30 avertissements liés au répertoire local `staticfiles` absent. |
| Frontend | ESLint et contrôle CSS logique réussis ; TypeScript réussi ; **53 tests sur 14 fichiers passés** ; `next build` réussi. |
| OpenAPI | Validation DRF réussie ; le YAML généré du backend et les types TypeScript générés correspondent exactement aux artefacts du frontend. |
| Dépendances | `npm audit` : 0 vulnérabilité ; `pip-audit` : aucune vulnérabilité connue dans les dépendances Python runtime. |
| Images de production | Les cibles Docker `prod` backend et frontend se construisent localement. Aucune image n’a été publiée ni exécutée dans un environnement de préproduction. |

`manage.py check --deploy` signale six réglages non sécurisés pour un déploiement : HSTS absent, redirection HTTPS absente, clé secrète locale faible, cookies de session et CSRF non `Secure`, et `DEBUG=true`. Le contrôle a été exécuté avec la configuration Docker de développement. Il confirme que la configuration de production et son contrôle restent à faire ; il ne qualifie pas à lui seul un déploiement inexistant.

## État par étape

| Étape | Évaluation | Éléments observés et travail restant |
|---|---|---|
| **A — Intégration** | **Partielle** | Le workflow CI est configuré et les contrôles locaux passent. Il n’existe pas ici de SHA candidat propre, de résultat CI distant confirmé, de revue/fusion constatée ni de preuve de publication GHCR. Le workflow ne publie les images que sur un push réussi sur `main`. |
| **B — Décisions et expérience** | **Partielle** | Les routes, le mapping technique et les décisions encore ouvertes sont documentés. Q-01 et Q-03/Q-04 restent non résolues ; la spécification d’écrans/états, la revue linguistique et l’acceptation produit/visuelle ne sont pas consignées. |
| **C — CMS, comptes et gouvernance** | **Partielle** | Les pages Wagtail typées, la taxonomie, les modèles d’annuaire, l’administration et les revendications existent côté backend. Il manque les comptes/profils, consentements versionnés, export/suppression, matrice des rôles métier, MFA, gouvernance des données et validation complète des migrations sur des données existantes. L’interface de revendication n’est pas livrée. |
| **D — Parcours publics et contrats** | **Partielle** | Accueil, rubriques localisées, pages CMS, actualités, annuaire, recherche et états vides/erreur existent. Les listes CMS ont recherche textuelle et pagination, mais pas de filtres taxonomiques UI. Les pages légales, les destinations approuvées et l’état connecté restent absents ; la revue visuelle demeure ouverte. |
| **E — Acceptation avant collecte** | **Non validée** | Les suites unitaires/API passent, mais le dépôt ne comporte pas de suite E2E navigateur couvrant les parcours demandés. La vérification complète responsive/RTL, l’audit accessibilité, la relecture des trois langues et l’acceptation du porteur ne sont pas prouvés. **La collecte doit donc rester fermée.** |
| **F — Veille et qualification** | **Non implémentée / bloquée** | Pas de registre de sources, collecteurs, ingestion, provenance versionnée, déduplication ou file de revue. C’est cohérent avec Q-07 et les autorisations encore requises. |
| **G — Diffusion et mesure** | **Non implémentée / conditionnelle** | Pas de newsletter, abonnement, liste d’attente, analytics métier ou prestataire d’envoi. Les décisions Q-02/T-05/T-06 et la gouvernance des données restent ouvertes. |
| **H — Lancement et exploitation** | **Non validée** | Les images se construisent, mais aucun choix d’hébergement, préproduction, TLS/HSTS/CSP/cookies de production, MFA, sauvegarde/restauration, procédure de retour arrière ou dossier Go/No-Go n’est vérifié. Aucun Go humain n’est consigné. |

## Écart de décision à résoudre avant d’activer un marché

Le plan indique que Q-01 reste provisoire et qu’aucun pays n’est actif (§2.1–2.2). Pourtant, la migration [`0003_copy_legacy_taxonomies.py`](../../../backend/apps/directory/migrations/0003_copy_legacy_taxonomies.py) rend `MA` actif, et la base locale contient effectivement le taxon `MA` actif. L’endpoint public `/api/v1/taxonomy/taxa/?kind=country` renvoie Maroc, même quand `DIRECTORY_PUBLIC_LISTINGS_ENABLED=false`. L’endpoint dédié aux pays de l’annuaire renvoie, lui, une liste vide grâce à ce flag.

> L’ADR 0015 a aussi décrit « Maroc seul » comme valeur par défaut, alors que le plan directeur actuel dit de ne pas activer de pays. Il faut confirmer quelle décision prévaut. Si Q-01 reste provisoire, le comportement des migrations et de l’API taxonomie doit être aligné avant de considérer cette porte sécurisée ; si MA est accepté, le plan et le statut de la décision doivent être mis à jour.

## Éléments du plan déjà prouvés

- Le contenu de démonstration est protégé hors `DEBUG`; l’annuaire local est fermé par défaut et la base auditée ne contient aucune organisation ni fiche publiée.
- Les routes fr/en/ar et les rubriques Actualités, Réglementation, Ressources, Glossaire et Agenda sont générées à partir d’une configuration commune.
- La recherche est reliée aux API CMS et annuaire ; les tests et le client protègent la pagination/limitation et le comportement `no-store`.
- Le logo reste un placeholder absent (`siteConfig.logo === null`). La suppression ESLint ciblée est justifiée sur la balise et le lint passe. Le point correspondant de l’étape E a été coché dans le plan pendant cet audit.
- Les catégories de taxonomie existent, mais aucune donnée d’annuaire métier n’est préchargée. La base locale contient seulement le pays MA en plus des huit catégories.

## Ordre de clôture conseillé

1. Faire trancher Q-01 et réconcilier le statut de MA entre ADR, migration, API et plan.
2. Établir un candidat propre par PR/lot, obtenir la CI et les artefacts sur son SHA, puis faire la revue et la fusion humaines.
3. Faire valider la spécification produit/visuelle B et terminer les rôles, règles de données et parcours C nécessaires au périmètre retenu.
4. Compléter les filtres et destinations UI retenus, puis les parcours E2E, RTL, accessibilité et relecture fr/en/ar.
5. Faire prononcer et consigner la porte E avant d’ouvrir F. G et H restent conditionnelles à leurs décisions propres.

## Avancement du lot d’implémentation — 11 décembre 2026

À la suite des arbitrages du porteur, les éléments suivants ont été ajoutés au worktree local :

- **Comptes V1 techniques :** inscription avec compte inactif jusqu’à vérification e-mail, vérification à jeton à usage unique, connexion par identifiant ou e-mail, sessions Django, profil minimal avec préférence de langue, déconnexion et réinitialisation du mot de passe. Les endpoints sont limités en débit ; les réponses de demande de vérification/réinitialisation réduisent l’énumération des comptes. L’activation publique est désactivée par défaut hors `DEBUG`.
- **BFF Next.js :** les pages navigateur passent par des routes same-origin allowlistées ; les mutations obtiennent un jeton CSRF et relaient les cookies de session sans exposer une URL backend au navigateur.
- **Revendiquer une fiche :** le détail annuaire mène au formulaire protégé par session. L’interface distingue succès créé, conflit, refus et service fermé ; elle ne crée pas de compte ni de fiche et n’invente pas de validation de propriété.
- **Filtres CMS :** les listes proposent le filtre de thème alimenté par la taxonomie API et le conservent avec la pagination.
- **Garde de périmètre :** aucun persona, consentement facultatif, texte légal, export/suppression, fiche d’entreprise ou contenu tiers n’a été fabriqué. L’activation et ces règles restent à arbitrer.
- **Vérifications locales rejouées :** migration `accounts.0001_initial` appliquée ; `pytest` backend : 44 tests passés ; `mypy config apps` : 63 fichiers sans erreur ; vérification `makemigrations --check` : aucune migration manquante ; lint, contrôle CSS logique et TypeScript frontend passés ; suite frontend : 57 tests sur 15 fichiers passés ; E2E Playwright : **2 tests passés**, dont le cycle complet inscription → vérification → connexion e-mail → profil/langue → déconnexion → réinitialisation → connexion par identifiant, plus axe sur la connexion arabe sans violation. La première exécution E2E avait révélé des défauts de contraste et de libellé accessibles, l’origine Compose non approuvée par CSRF et une soumission native GET pouvant exposer des champs dans l’URL ; ces points sont corrigés et couverts par le contrôle rejoué.
- **Limites :** ces changements sont encore un worktree local non attribué à un commit candidat ; aucune CI GitHub, revue humaine, publication d’image ou validation visuelle par le porteur n’est revendiquée. La porte E reste ouverte pour les E2E CMS/annuaire/aperçu, la revue responsive/RTL et accessibilité complète, la relecture linguistique et l’acceptation produit.
