# 0008 — Montée en Next.js 16 et Sentry 11

- **Statut :** Accepté le 01/12/2026 ; montée anticipée et vérifiée localement le 07/12/2026, avant le premier déploiement public. La validation CI GitHub reste à faire.
- **Date :** 29/11/2026

## Contexte

Le socle utilise Next.js 15.5.29, `@sentry/nextjs` 9.47.2, next-intl 4.16.2 et ESLint 8.57.1, qui est en fin de vie.
Next.js 16 est sorti le 21/10/2025 [1]. Les vulnérabilités hautes restantes de `npm audit`
(voir « État des dépendances ») ne se corrigent qu'avec une montée de version majeure. D-2 reporte cette montée
avant le premier déploiement public et interdit `next/image` d'ici là.

## Changements de Next.js 16 qui touchent ce dépôt [2]

| Sujet | Changement | Impact ici |
| --- | --- | --- |
| Node.js et TypeScript | Node.js 20.9+ et TypeScript 5.1+ minimum | Aucun : les images sont en Node 22 et TypeScript 5.9 |
| `middleware.ts` | Renommé `proxy.ts`, avec l’export `proxy`. Le runtime est `nodejs`, pas edge. L’ancien nom est déprécié | `frontend/middleware.ts` (next-intl) est à renommer. La documentation de next-intl montre déjà `proxy.ts` avec `createMiddleware(routing)` [4] |
| Bundler | Turbopack par défaut pour `next dev` et `next build`, `--webpack` pour revenir en arrière | Il faut vérifier `withSentryConfig`, qui s’appuie sur webpack. Le dev serait probablement bien plus rapide (cf. lenteurs du montage Windows) |
| API asynchrones | L’accès synchrone à `params`, `searchParams`, `cookies()` et `headers()` est supprimé | Aucun : le code utilise déjà `await params` et `await searchParams` |
| `next lint` | Commande supprimée ; `next build` ne lance plus le lint | Aucun pour la commande : `npm run lint` appelle `eslint .`. Mais `eslint-config-next@16` exige ESLint 9+ en *flat config*, donc il faut migrer `.eslintrc.json` |
| `next/image` | Nouveaux défauts : `minimumCacheTTL` de 4 h, `qualities` à `[75]`, IP locales bloquées | Aucun : `next/image` n’est pas utilisé (D-2) |
| Build | La sortie de build n’affiche plus les tailles | Aucun |
| `output: "standalone"`, `clientTraceMetadata` | Non mentionnés dans le guide de migration | À vérifier pendant la montée |

## Bibliothèques associées

- **Sentry** : le guide de migration 10 → 11 [3] fixe Node.js 20.19+ et Next.js 14+ comme minimums. Il remplace `sendDefaultPii` par
  `dataCollection`, et une valeur non définie collecte **tout** par défaut. C'est un point sensible au regard de l'exigence
  « Sentry sans données personnelles », à configurer explicitement. Le guide passe aussi au *span streaming* par défaut.
  La version de `@sentry/nextjs` qui supporte officiellement Next.js 16 n'est pas indiquée dans les pages consultées : il faut la vérifier sur la
  matrice de compatibilité avant la montée.
- **next-intl** : la documentation présente `proxy.ts` comme la convention à partir de Next.js 16 [4]. La version minimale
  de next-intl compatible n'y est pas indiquée : il faut la vérifier dans le changelog.
- **ESLint** : la version 8 n'est plus maintenue. La montée en version 9 et en *flat config* accompagne `eslint-config-next@16`.

## Options

1. Monter maintenant, pendant le sprint 0.
2. Monter en une fois, dans un lot dédié, avant le premier déploiement public (D-2).
3. Rester en Next.js 15 tant qu'il reçoit des correctifs de sécurité.

## Recommandation

Option 2. Effort estimé : 1 à 2 jours, comprenant les tâches suivantes.

- Renommer `middleware.ts` en `proxy.ts`.
- Passer à ESLint 9 et à la *flat config*.
- Faire la montée de Sentry 11, avec un `dataCollection` explicite et minimal.
- Choisir entre Turbopack et `--webpack` pour le build. Si Turbopack est retenu, adapter la configuration Sentry et tester le build.
- Relancer l'ensemble des contrôles et le parcours de la preuve de concept.

Les risques principaux sont la compatibilité de `withSentryConfig` avec Turbopack et les changements de collecte par défaut de Sentry.

## État des dépendances au 29/11/2026

Résultat de `npm audit --omit=dev` : 0 critique, 2 hautes et 27 modérées. Pour `pip-audit`, les dépendances d'exécution ne présentent aucune vulnérabilité connue.

| Paquet | Gravité | Chaîne | Correctif | Exposition réelle |
| --- | --- | --- | --- | --- |
| `postcss` 8.4.31 | Haute | `next@15.5.29` → `postcss` (copie embarquée par Next) | `next@16.4.6`, donc une version majeure | Faible. Next n'utilise PostCSS qu'au build, sur le CSS du projet, sans CSS fourni par des tiers |
| `sharp` 0.34.5 | Haute | `next@15.5.29` → `sharp` (dépendance optionnelle) | `sharp@0.35.6`, publié le 28/11/2026, moins de deux semaines avant cet ADR, donc refusé par la règle des dépendances | Nulle tant que `next/image` n'est pas utilisé (D-2), car sharp ne sert qu'à l'optimisation des images |
| `@opentelemetry/*`, `glob`, `minimatch`, `uuid` | Modérée | `@sentry/nextjs@9.47.2` | `@sentry/nextjs@11`, donc une version majeure | Instrumentation serveur de Sentry, inactive sans DSN en développement |
| `pytest` 8.4.2 (dev) | PYSEC-2026-1845 | Dépendance de dev directe | `pytest@9.0.3`, donc une version majeure | Outil de test seulement, absent de l'image de production |

Le correctif de `sharp` deviendra admissible le 12/12/2026. Il pourra alors passer par `npm audit fix`, sans version majeure, avant la montée en Next.js 16.

## Sources

1. Next.js 16, billet de sortie : https://nextjs.org/blog/next-16
2. Guide de migration vers Next.js 16 : https://nextjs.org/docs/app/guides/upgrading/version-16
3. Sentry pour Next.js, migration 10.x → 11.x : https://docs.sentry.io/platforms/javascript/guides/nextjs/migration/v10-to-v11.md
4. next-intl, middleware et proxy : https://next-intl.dev/docs/routing/middleware
