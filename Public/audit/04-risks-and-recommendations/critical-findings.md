# Registre unique des constats · 29 décembre 2026

Aucune anomalie critique confirmée. Chaque entrée est comptée une fois. La gravité mesure la conséquence possible. La confiance concerne le constat décrit. Les références courtes renvoient aux [observations SSH](../evidence/infrastructure/observations.md). Les recommandations restent à réaliser.

## INF-01 · Exploitation

**Élevée · P1 · Inaccessible** — Confiance élevée.

Le déploiement Africa-Chain n’est pas attribuable à la machine visitée.

- **Preuve** — A1, A2, D1, D3 et relevé SC-Hub-1 dans 02-infrastructure/sc-hub.md
- **Impact** — Une décision de mise en ligne pourrait concerner le mauvais environnement.
- **Action proposée** — Distinguer explicitement les services de collecte SC-Hub-1 de la cible web Africa-Chain. Obtenir un inventaire filtré des états, références immuables d’images, ports, montages et révision.
- **Dépendances** — Responsable d’exploitation et accès de lecture autorisé

## OPS-01 · Reprise

**Élevée · P1 · Risque potentiel** — Confiance moyenne.

Aucune restauration applicative démontrée dans les éléments accessibles.

- **Preuve** — B1, backend/config/settings.py:108–111, docker-compose.yml:128
- **Impact** — Perte de contenus, de comptes ou de médias si la reprise est incomplète.
- **Action proposée** — Obtenir la preuve de sauvegarde conjointe base et médias et le rapport d’un exercice isolé respectant les objectifs de reprise.
- **Dépendances** — INF-01, responsables des données et stockage

## SEC-01 · Séparation des environnements

**Élevée · P1 · Risque potentiel** — Confiance élevée sur le fichier local.

Le Compose local active par défaut debug, publie Mailpit et lance migrations, initialisation et serveur de développement.

- **Preuve** — docker-compose.yml:6–16,55–76,113–125
- **Impact** — Une réutilisation telle quelle sur un réseau ouvert exposerait des services de développement et modifierait la base au démarrage.
- **Action proposée** — Vérifier un manifeste de production dédié, images prod, courrier réel, migrations contrôlées et liste minimale de ports.
- **Dépendances** — INF-01 et manifeste cible

## SEC-04 · Périmètre réseau

**Moyenne · P1 · Hypothèse à vérifier** — Confiance élevée.

Politiques du pare-feu confirmées. Les exceptions détaillées, accès externes et terminaison TLS restent à vérifier.

- **Preuve** — N1, N2, H1, D3
- **Impact** — Impossible de valider la confidentialité des échanges publics et l’isolation des services internes.
- **Action proposée** — Faire rapprocher règles effectives, routage public, certificats et ports publiés de la liste des flux autorisés.
- **Dépendances** — INF-01 et administrateur réseau

## APP-01 · Comptes

**Moyenne · P1 · Anomalie confirmée** — Confiance élevée.

L’inscription conserve le compte inactif et demande de consulter la messagerie même si l’envoi lève une exception.

- **Preuve** — backend/apps/accounts/api_views.py:104–135,235–255,341–352
- **Impact** — Activation bloquée jusqu’à un renvoi réussi. Une réponse générique peut masquer une panne de courrier.
- **Action proposée** — Conserver les réponses de confidentialité, tracer les échecs sans données personnelles, prévoir reprise et test de panne SMTP.
- **Dépendances** — Service de courrier et supervision

## DB-01 · Intégrité

**Moyenne · P2 · Risque potentiel** — Confiance élevée sur le modèle.

Le champ country accepte une référence Taxon sans restriction de catégorie visible dans le modèle ou son administration. La liste de pays exige la catégorie country.

- **Preuve** — backend/apps/directory/models.py:69–122, admin.py:12–18, api_views.py:126–140
- **Impact** — Une fiche pourrait avoir un pays incohérent avec les filtres.
- **Action proposée** — Restreindre les choix et valider la catégorie pour chaque chemin d’écriture. Tester un taxon non géographique.
- **Dépendances** — Règles de taxonomie et contrôle préalable des données

## API-01 · Contrat

**Moyenne · P2 · Anomalie confirmée** — Confiance élevée.

La vue taxa interprète kind, active et locale. OpenAPI ne décrit que page et page_size.

- **Preuve** — backend/apps/taxonomy/api_views.py:17–64, frontend/lib/api/openapi.yml:384–400
- **Impact** — Les consommateurs générés ignorent des filtres pris en charge.
- **Action proposée** — Déclarer les trois paramètres, leurs valeurs admises et erreurs, régénérer le client et vérifier la parité en CI.
- **Dépendances** — Contrat DRF

## UI-01 · Routage

**Moyenne · P2 · Risque potentiel** — Confiance moyenne.

La résolution de détail choisit le premier résultat par langue et slug. La rubrique est résolue avant le détail.

- **Preuve** — frontend/lib/wagtail.ts:385–415 et frontend/app/[locale]/[slug]/page.tsx:38,105
- **Impact** — Des slugs identiques dans des branches distinctes pourraient afficher le mauvais contenu.
- **Action proposée** — Décider de l’unicité par langue ou conserver le chemin hiérarchique. Tester doublons et slugs réservés.
- **Dépendances** — Politique de liens et rédaction

## OPS-02 · Disponibilité

**Moyenne · P2 · Fait vérifié** — Confiance élevée.

La sonde health renvoie une constante et conditionne le démarrage local du worker.

- **Preuve** — backend/config/urls.py:18–19, docker-compose.yml:70–91
- **Impact** — Un processus peut répondre pendant une panne de dépendance.
- **Action proposée** — Séparer vivacité et aptitude à servir. Tester en environnement isolé les indisponibilités de la base et du courtier.
- **Dépendances** — Choix de supervision

## SEC-02 · Comptes

**Moyenne · P2 · Hypothèse à vérifier** — Confiance moyenne.

Le relais ne transmet pas d’adresse cliente dans sa liste explicite. Les vues appliquent des quotas par portée.

- **Preuve** — frontend/lib/backend-proxy.ts:8–26, backend/config/settings.py:146–153, accounts/api_views.py:90–141
- **Impact** — Plusieurs visiteurs anonymes pourraient partager un quota de connexion.
- **Action proposée** — Vérifier en recette la distinction de deux clients et fixer la politique d’identité au niveau du proxy de confiance.
- **Dépendances** — Architecture réseau et cache effectif

## SEC-03 · Confidentialité

**Moyenne · P2 · Risque potentiel** — Confiance moyenne.

Le jeton d’aperçu transite en paramètre d’URL dans le relais et l’API.

- **Preuve** — frontend/app/api/preview/route.ts:4–18, backend/config/api.py:58–76
- **Impact** — Une conservation des chaînes de requête pourrait divulguer un accès temporaire à un brouillon.
- **Action proposée** — Vérifier la suppression des paramètres dans tous les journaux et tester expiration et absence de cache partagé.
- **Dépendances** — Accès aux politiques de journalisation

## DEP-01 · Dépendances

**Moyenne · P2 · Risque potentiel** — Confiance élevée sur les déclarations.

Les exigences Python sont des intervalles et les versions réellement livrées ne sont pas disponibles.

- **Preuve** — backend/requirements*.txt, backend/Dockerfile, D1
- **Impact** — Résolution variable entre builds et traçabilité incomplète des avis de sécurité.
- **Action proposée** — Associer à chaque image un inventaire de versions résolues et un bilan de dépendances daté. Définir une politique de verrouillage.
- **Dépendances** — CI et registre d’images

## UI-02 · Localisation

**Faible · P3 · Fait vérifié** — Confiance élevée.

L’entrée d’aperçu cible systématiquement la route française.

- **Preuve** — frontend/app/api/preview/route.ts:11–17
- **Impact** — Habillage potentiellement différent pour la relecture arabe ou anglaise.
- **Action proposée** — Confirmer la langue attendue puis tester les trois aperçus, dont le sens RTL.
- **Dépendances** — Décision éditoriale

## UI-03 · Référencement

**Faible · P3 · Risque potentiel** — Confiance moyenne.

Les métadonnées dynamiques observées sont définies au niveau du site.

- **Preuve** — frontend/app/[locale]/layout.tsx:13–25 et recherche generateMetadata dans app
- **Impact** — Titres de contenus potentiellement peu distinctifs.
- **Action proposée** — Vérifier le HTML de deux articles publiés et définir des titres propres aux pages si nécessaire.
- **Dépendances** — Contenus de recette

## QUAL-01 · Maintenabilité

**Faible · P3 · Fait vérifié** — Confiance élevée.

Deux paires de corps Python identiques et une commande de gestion de 91 lignes.

- **Preuve** — 01-repository/dependencies-quality.md, index python.txt
- **Impact** — Évolution divergente de règles partagées ou régression des droits.
- **Action proposée** — Mutualiser les règles si leur évolution est commune et isoler les étapes de configuration sous tests d’idempotence.
- **Dépendances** — Tests de non-régression

## SYS-01 · Système

**Information · P2 · Fait vérifié** — Confiance élevée.

Treize erreurs visibles sur 24 heures et sept paquets actualisables, sans panne courante démontrée.

- **Preuve** — J1, H2, S3
- **Impact** — Un incident récurrent pourrait passer inaperçu.
- **Action proposée** — Distinguer erreurs de démarrage et récurrences puis vérifier la classification des mises à jour avec des index validés.
- **Dépendances** — Administrateur système

## PERF-01 · Performance

**Information · P3 · Hypothèse à vérifier** — Confiance faible.

Recherche multi-champs avec distinct et tri, sans mesure de coût.

- **Preuve** — backend/apps/directory/api_views.py:67–123
- **Impact** — Latence possible quand le catalogue grandit.
- **Action proposée** — Mesurer latence et plans sur données synthétiques avant de décider d’un index.
- **Dépendances** — Corpus de recette représentatif
