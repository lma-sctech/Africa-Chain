# Politique d’accès public et comptes

**Statut :** décision produit approuvée par le porteur le 16 décembre 2026.
**Portée :** accès des visiteurs, membres, éditeurs/réviseurs et administrateurs dans la V1 d’Africa-Chain.
**Distinction :** cette politique fixe les droits visés ; elle ne prétend pas que toutes les protections ou interfaces sont déjà implémentées.

## 1. Principe directeur

**La lecture est publique par défaut. La connexion est requise pour accéder à ses propres données ou effectuer une action qui crée, modifie ou revendique des données. La publication reste sous contrôle éditorial.**

L’authentification confirme l’identité de session ; elle n’accorde pas automatiquement de rôle, de propriété sur une organisation, ni de droit de publication. Chaque endpoint doit vérifier lui-même les permissions. Cacher un bouton dans l’interface ne constitue pas un contrôle d’accès.

## 2. Matrice d’accès cible

| Fonction | Visiteur anonyme | Membre connecté | Éditeur / réviseur | Administrateur |
|---|---|---|---|---|
| Lire les pages CMS publiées | Autorisé | Autorisé | Autorisé | Autorisé |
| Lire une ressource téléchargeable | Autorisé si sa publication et ses droits sont approuvés | Idem | Idem | Idem |
| Lire une entrée de glossaire publiée | Autorisé si le texte est validé et réutilisable | Idem | Idem | Idem |
| Lire/rechercher l’annuaire public | Autorisé pour les fiches publiées, vérifiées et autorisées | Idem | Idem | Idem |
| Créer un compte, se connecter, vérifier l’adresse, récupérer l’accès | Autorisé sans session | Autorisé selon l’action | Par comptes de staff séparés selon les règles d’administration | Par comptes de staff séparés |
| Consulter ou modifier son profil privé | Refusé | Autorisé uniquement sur son propre profil | Profil membre non accessible par défaut | Selon besoin et permission auditable |
| Déposer une revendication d’organisation | Refusé | Autorisé si l’adresse est vérifiée et si la fonction est ouverte | Examiner et décider ; ne pas s’auto-attribuer une revendication | Gérer les réviseurs et cas exceptionnels |
| Suivre le statut de sa revendication | Refusé | Autorisé uniquement pour ses propres demandes (interface/API à vérifier ou compléter) | Autorisé selon le rôle de revue | Autorisé selon le besoin opérationnel |
| Créer, modifier ou publier une fiche publique d’organisation | Refusé | Refusé ; une revendication ne donne pas ce droit | Autorisé selon habilitation et workflow | Autorisé selon habilitation |
| Rédiger, réviser, publier ou retirer un contenu CMS | Refusé | Refusé | Selon les permissions Wagtail séparées | Selon les permissions d’administration |
| Parcourir une liste publique de membres | Non prévu en V1 | Non prévu en V1 | Non prévu | Non prévu |

## 3. Règles publiques

### Contenus éditoriaux, recherche et ressources

- Les pages publiées, la recherche et les ressources approuvées sont accessibles sans inscription.
- Les brouillons et aperçus éditoriaux restent soumis aux permissions et mécanismes d’aperçu Wagtail ; ils ne sont jamais exposés par l’API publique ordinaire.
- Une ressource est publiable et téléchargeable publiquement seulement si sa provenance, ses droits, sa langue, ses métadonnées et sa procédure de retrait sont vérifiés.
- Une panne ou un accès refusé ne doit jamais être transformé en résultat vide qui ferait croire à une consultation réussie.

### Glossaire et dictionnaire ASCM

- Les définitions originales d’Africa-Chain peuvent être publiques après validation éditoriale.
- Le fichier ASCM fourni est une source de travail reçue, pas une autorisation de reproduire ou publier ses entrées.
- Aucune entrée, traduction ou extrait dérivé du dictionnaire ne sera publié avant vérification des droits et de la forme de réutilisation permise. Le fait de réserver le texte aux utilisateurs connectés ne remplace pas cette vérification.

### Annuaire public

- Les fiches sont visibles sans compte seulement si l’organisation est vérifiée, la fiche approuvée et publiée, le pays actif et l’autorisation de publication documentée.
- Le lancement ne comprend que le périmètre produit du Maroc.
- Seuls les champs explicitement approuvés pour publication apparaissent dans les réponses publiques. Les données de compte, adresses électroniques privées, preuves de revendication, notes de revue et données internes ne sont jamais renvoyées dans les endpoints publics.
- Une fiche importée n’est ni vérifiée ni publiée automatiquement. Un retrait ou une contestation doit pouvoir être traité par le responsable désigné.

## 4. Règles d’authentification et des comptes

- La lecture n’exige pas de compte ; inscription, connexion et récupération sont accessibles aux visiteurs.
- Le profil est privé et accessible au seul propriétaire, avec les données strictement nécessaires aux fonctions du lancement.
- La création de compte ne rend pas le profil visible et ne donne pas de rôle éditeur, réviseur ou propriétaire d’organisation.
- La vérification de l’adresse e-mail est requise avant qu’un compte puisse ouvrir une session et avant toute revendication.
- Le membre peut agir uniquement sur son propre profil et consulter uniquement ses propres demandes de revendication.
- La liste publique de membres, la personnalisation par persona, les favoris, les alertes et les fonctions marketing ne font pas partie des droits du lancement décidés ici.
- Les comptes d’administration et d’édition sont distincts des comptes membres. Le moindre privilège s’applique : rôle d’édition, revue et publication séparés lorsque cela est opérationnellement possible.

## 5. Workflow de revendication d’une fiche

1. Le visiteur consulte une fiche publique d’organisation déjà approuvée.
2. Il se connecte ou crée un compte et vérifie son adresse e-mail.
3. Il transmet une demande avec le lien vers l’organisation, les éléments de preuve et un message utile à l’examen.
4. La demande est privée, horodatée et mise en attente de revue ; elle n’altère pas la fiche visible.
5. Un réviseur habilité approuve ou rejette la demande et consigne la décision selon la procédure de gouvernance.
6. Une éventuelle gestion autonome ultérieure par une organisation fera l’objet d’une décision distincte. Elle n’est pas déduite de la revendication.

La politique approuve le principe d’une revendication authentifiée et vérifiée. Les pièces justificatives acceptées, les critères de décision, les délais de réponse, les motifs communiqués et les recours restent à formaliser par l’équipe responsable.

## 6. Rôles et responsabilité

| Rôle | Attributions minimales |
|---|---|
| Visiteur | Lire uniquement les contenus et fiches publiés pour le public. |
| Membre | Gérer son compte privé, déposer et suivre ses propres revendications. Aucun droit de publication. |
| Éditeur | Créer ou corriger des brouillons CMS selon les rubriques confiées. |
| Réviseur / modérateur | Vérifier la provenance, la qualité, l’autorisation, les fiches et les revendications ; publier/retirer seulement si cette permission est accordée. |
| Administrateur | Gérer les rôles, la configuration et les accès techniques ; toute intervention sur des données personnelles doit être limitée et traçable. |

Les rôles éditeur, réviseur et administrateur sont des permissions de staff, pas des attributs auto-déclarés par l’utilisateur. Le choix des personnes habilitées et les protections d’administration doivent être documentés avant l’ouverture publique.

## 7. Activation contrôlée

Les fonctions disposent de portes d’activation distinctes :

- **Comptes publics :** inscription et sessions n’ouvrent que lorsque l’envoi de courriel, la récupération de compte, la politique de données, la sécurité et le support sont prêts.
- **Annuaire public :** activation uniquement après import contrôlé, vérification des organisations, autorisations et approbation des fiches ; si aucune fiche n’est prête, ne pas simuler une couverture active.
- **Revendications :** activation uniquement après mise en place du rôle réviseur, du workflow, du traitement des preuves et de l’exigence d’adresse vérifiée côté serveur.

Les interrupteurs existants (`PUBLIC_ACCOUNTS_ENABLED`, `DIRECTORY_PUBLIC_LISTINGS_ENABLED`, `DIRECTORY_CLAIMS_ENABLED`) restent fermés par défaut hors environnement explicitement configuré. Les trois capacités sont activées séparément ; ouvrir les comptes ne doit pas ouvrir l’annuaire ou les revendications par effet de bord.

## 8. État technique constaté et écarts à traiter

L’architecture observée comporte déjà les routes de compte, sessions Django, vérification d’adresse, récupération de mot de passe, profil minimal, proxy same-origin et contrôles de limitation d’inscription/connexion. L’API d’annuaire sépare déjà lecture publique et revendication authentifiée ; les fiches renvoyées sont filtrées selon leur état de publication et de vérification.

Avant d’aligner le code sur la politique, vérifier ou compléter explicitement :

- le contrôle serveur d’adresse vérifiée sur l’endpoint de revendication, même si le flux de connexion standard refuse déjà les comptes non vérifiés ;
- l’accès membre à ses demandes et l’affichage de leur statut, puisque le parcours complet doit être spécifié et testé ;
- les champs exacts du profil, leur visibilité et la suppression du compte ;
- les permissions Wagtail d’édition, de revue, de publication, de retrait et les rôles d’annuaire ;
- le traitement de la preuve de revendication, sa conservation et son effacement ;
- la configuration de production des sessions, CSRF, HTTPS, cookies, limitation anti-abus, e-mail, logs, sauvegardes et alertes ;
- les réponses API publiques pour confirmer qu’aucun champ privé ou interne n’est exposé.

Les flags et tests présents ne valent pas preuve de conformité complète ni autorisation de mise en production.

## 9. Références

- [Vision produit et feuille de route V2](vision-et-feuille-de-route-v2.md)
- [Plan de continuité UI et socle backend](../05-suivi/PLAN_CONTINUITE_UI_SOCLE_BACKEND.md)
- [Architecture actuelle et données observées](../02-architecture/architecture-et-donnees.md)
- [ADR 0018 — Frontière Africa-Chain / projet de collecte](../04-decisions/adr/0018-frontiere-projet-collecte.md)
