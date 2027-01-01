# Africa-Chain

Socle technique du hub logistique Africa-Chain. Le backend Django et Wagtail est headless ; le frontend Next.js
est servi en `/fr`, `/ar` et `/en`. Les décisions d’architecture sont dans [Documentations/documentations-actualisées/04-decisions/adr/](Documentations/documentations-actualisées/04-decisions/adr/README.md).

Dépôt GitHub : [lma-sctech/Africa-Chain](https://github.com/lma-sctech/Africa-Chain).

Pour un état « as built » de l’architecture et du modèle de données, voir le
[document de référence pour audit](Documentations/documentations-actualisées/02-architecture/architecture-et-donnees.md).

La suite du développement jusqu’à la préparation de la V1.0 est suivie dans le [plan directeur](Documentations/documentations-actualisées/05-suivi/PLAN_CONTINUITE_UI_SOCLE_BACKEND.md).

## Développement local

Prérequis : Docker Desktop avec Docker Compose. Les dépendances Python et Node sont
installées dans les images et les conteneurs. Ne créez ni environnement Python ni
`node_modules` sur l’hôte.

```powershell
Copy-Item .env.example .env
docker compose up --build
```

| Service | Adresse |
| --- | --- |
| Frontend | http://localhost:3000/fr |
| Back-office Wagtail | http://localhost:8000/cms/ |
| API Wagtail | http://localhost:8000/api/v2/pages/ |
| Schéma OpenAPI de l’API DRF | http://localhost:8000/api/schema/ |
| Boîte e-mail de développement (Mailpit) | http://localhost:8025 |

Les parcours de compte V1 (inscription, vérification d’adresse, connexion par nom d’utilisateur ou e-mail,
profil/langue, déconnexion et réinitialisation du mot de passe) sont accessibles sous
`/fr/compte/`, `/en/compte/` et `/ar/compte/`. Ils sont activés par défaut en développement uniquement ;
`PUBLIC_ACCOUNTS_ENABLED` doit être explicitement configuré pour les activer ailleurs. Les e-mails de
vérification et de réinitialisation sont capturés par Mailpit en local. Les règles de consentement,
d’export et de suppression ne sont pas encore définies et ces fonctions ne sont donc pas proposées.

En mode développement (`DJANGO_DEBUG=true`), Compose crée et publie une page Wagtail de démonstration
(`bienvenue`). La commande refuse de s’exécuter lorsque `DEBUG` est désactivé et ne modifie jamais
une page existante. Pour accéder au back-office, créez un compte :

```powershell
docker compose exec backend python manage.py createsuperuser
```

Les valeurs par défaut du Compose sont réservées au développement. Les données PostgreSQL,
les dépendances Node, le cache Next.js (`.next`) et le cache npm sont stockés dans des volumes Docker.

> **Sous Windows**, le code est monté depuis le disque de l’hôte, ce qui est lent. Le premier
> affichage de chaque page Next.js en développement peut prendre plusieurs minutes sur une machine
> chargée. Les affichages suivants sont rapides. Prévoyez au moins 8 Go de mémoire disponible pour Docker.

### Variables d’environnement

| Variable | Rôle | Valeur locale |
| --- | --- | --- |
| `FRONTEND_BASE_URL` | URL publique du frontend, utilisée pour les redirections Django, l’aperçu Wagtail et la redirection de `/api/preview` | `http://localhost:3000` |
| `WAGTAILAPI_BASE_URL` | URL publique de l’API, utilisée dans les `detail_url` de l’API Wagtail | `http://localhost:8000` |
| `WAGTAILADMIN_BASE_URL` | URL du back-office dans les e-mails et les notifications | `http://localhost:8000/cms/` |
| `INTERNAL_API_URL` | URL de l’API vue depuis le conteneur Next.js | `http://backend:8000` |
| `DIRECTORY_PUBLIC_LISTINGS_ENABLED` | Active les fiches publiques de l’annuaire en local | `false` |
| `DIRECTORY_CLAIMS_ENABLED` | Active les demandes de revendication (requiert aussi l’annuaire public) | `false` |
| `DJANGO_SECRET_KEY` | Clé secrète, **obligatoire** hors mode debug | valeur locale du `.env` |

## Preuve de concept Wagtail headless

1. Dans http://localhost:8000/cms/, créez une page standard sous la racine du site
   (titre, slug, introduction), puis publiez-la.
2. Ouvrez http://localhost:3000/fr/<slug> : le titre et l’introduction s’affichent. La même page
   s’affiche aussi sous `/ar/<slug>` (de droite à gauche) et sous `/en/<slug>`.
3. Modifiez l’introduction sans publier, puis ouvrez l’aperçu. Next.js affiche le brouillon
   (`/fr/apercu`), alors que `/fr/<slug>` montre toujours la version publiée.
4. « Voir en ligne » et toute URL publique de Django (`/`, `/<slug>/`) redirigent vers le frontend.
5. Si l’API est indisponible, l’accueil `/fr` affiche son texte de repli.

## Client d’API

Le schéma OpenAPI de l’API DRF et les types TypeScript générés sont commités dans
`frontend/lib/api/`. Après une modification de l’API :

```powershell
docker compose exec -T backend python manage.py spectacular --validate --fail-on-warn > frontend/lib/api/openapi.yml
docker compose run --rm --no-deps frontend npm run api:generate
```

La CI échoue si ces fichiers ne correspondent plus au backend. L’API Wagtail (`/api/v2/`) est
exclue du schéma : elle est appelée par `frontend/lib/wagtail.ts`.

## Images de production

```powershell
docker build --target prod -t africa-chain-backend backend
docker build --target prod -t africa-chain-frontend frontend
```

- **Backend** : gunicorn et whitenoise, utilisateur non root. Les fichiers statiques sont collectés au build.
  Les migrations ne sont pas lancées au démarrage : `python manage.py migrate` fait partie du déploiement.
  `DJANGO_SECRET_KEY`, `DATABASE_URL` et `DJANGO_ALLOWED_HOSTS` sont obligatoires.
  Après les migrations, exécuter `python manage.py configure_access_roles` pour créer les groupes
  réservés Africa-Chain et le workflow éditorial. La commande peut être rejouée ; elle échoue sans
  écraser un workflow racine Wagtail préexistant qui aurait une autre configuration. Affecter
  ensuite les comptes du personnel aux groupes validés ; le réviseur d’annuaire doit aussi être
  `is_staff` pour accéder à `/admin/`. Un même utilisateur ne peut pas cumuler rédacteur et
  éditeur-publicateur, et un auteur ne peut pas approuver son propre contenu.
- **Frontend** : sortie `standalone` de Next.js, utilisateur `node`. `INTERNAL_API_URL` est lue à l’exécution.

Après fusion sur `main`, la CI publie les deux images sur GHCR (`ghcr.io/lma-sctech/africa-chain-backend`
et `ghcr.io/lma-sctech/africa-chain-frontend`), avec les tags `main` et `sha-<commit>`.

## Contrôles

Ce sont les mêmes que dans la CI :

```powershell
docker compose run --rm backend ruff check .
docker compose run --rm backend ruff format --check .
docker compose run --rm backend mypy config apps
docker compose run --rm backend python manage.py makemigrations --check --dry-run
docker compose run --rm backend pytest
docker compose run --rm --no-deps frontend npm run lint
docker compose run --rm --no-deps frontend npm run typecheck
docker compose run --rm --no-deps frontend npm test
docker compose run --rm --no-deps frontend npm run build
docker compose run --rm --no-deps frontend npm audit --omit=dev --audit-level=critical
docker compose run --rm --no-deps frontend npm audit --audit-level=high
```

`npm run lint` vérifie aussi que le CSS n’emploie que des propriétés logiques (`ms-`, `ps-`, `start-`…),
condition du bon rendu en arabe.
