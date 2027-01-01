# Frontend Next.js

Revue statique du 29 décembre 2026. Chemins relatifs à frontend/. [Pages et routes](../evidence/repository/routes.txt).

- app/[locale]/layout.tsx valide la langue, installe next-intl, définit lang, dir, un lien d’évitement et la navigation. L’arborescence comporte 15 pages et 3 gestionnaires HTTP. lib/content-sections.ts associe les slugs aux rubriques avant la résolution d’un détail CMS dans [slug]/page.tsx.
- tsconfig.json active strict et noEmit. Les formulaires de components et les fonctions de lib/account-api.ts portent les interactions. Les paramètres d’URL pilotent la recherche et la pagination. ui.tsx, site-header.tsx, site-footer.tsx et cms-image.tsx sont mutualisés.
- lib/wagtail.ts et lib/directory.ts contrôlent les réponses à l’exécution, utilisent no-store et une échéance de 5 secondes. Le détail CMS demande successivement le type puis les champs. Les erreurs sont traitées localement dans [slug]/page.tsx, avec notFound pour une absence, et globalement dans app/global-error.tsx. Aucun temps réel mesuré.
- Les 171 chemins de messages sont identiques entre fr, en et ar. Ce contrôle ne juge pas la traduction. app/api/preview/route.ts dirige toujours vers /fr/apercu (UI-02). Le layout produit titre de site et description localisée. L’aperçu définit une directive robots. Aucun generateMetadata spécialisé par article repéré (UI-03).
- Les styles utilitaires et globals.css gèrent la mise en page. Le script scripts/check-logical-css.mjs et le scénario arabe Axe de e2e/accounts.spec.ts:96 visent le RTL et l’accessibilité. CmsImage rend un statut de repli en cas d’erreur. Affichage mobile, navigation au clavier et lecteurs d’écran non vérifiés.

La recherche limite chaque source à 20 éléments et attend les deux réponses (lib/search.ts, lib/wagtail.ts:378). Le contrat 03-contrats § Recherche unifiée prévoit le traitement de l’échec global. Le résultat n’est pas un catalogue exhaustif. Voir également UI-01 pour les collisions de routes.
