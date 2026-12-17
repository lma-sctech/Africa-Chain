# 0019 — Accès public, comptes et annuaire

- **Statut :** accepté par le porteur le 16/12/2026
- **Portée :** politique produit d’accès pour la V1 d’Africa-Chain
- **Détail opérationnel :** [Politique d’accès public et comptes](../../01-produit/politique-acces-public-et-comptes.md)

## Contexte

Le produit comprend à la fois des contenus publics, des comptes et des fonctions d’annuaire. Une séparation imprécise pourrait imposer une inscription inutile à la lecture, exposer des données de profil ou permettre à une revendication de modifier une fiche sans revue.

## Décision

1. La lecture est publique par défaut : pages CMS publiées, recherche, ressources approuvées, entrées de glossaire autorisées et fiches d’annuaire approuvées.
2. Les visiteurs peuvent accéder à l’inscription, la connexion, la vérification d’adresse et la récupération de compte sans être connectés.
3. L’authentification est exigée pour le profil privé et les actions utilisateur, dont une revendication d’organisation. L’adresse doit être vérifiée pour déposer cette demande.
4. Les fiches d’annuaire sont publiques seulement si l’organisation est vérifiée, la fiche approuvée/publiée et l’autorisation documentée. L’import seul ne déclenche pas la publication.
5. Une revendication exige une preuve et une revue humaine ; elle ne confère pas automatiquement la propriété de la fiche ni le droit de la modifier ou la publier.
6. Les profils membres ne sont pas publiquement listés. Aucun persona, favori, alerte ou ciblage marketing ne s’ajoute à la V1 par défaut.
7. Les rôles d’éditeur, réviseur/modérateur et administrateur sont distincts du rôle membre et sont attribués par le staff selon le moindre privilège.
8. Les fonctions de compte, d’annuaire public et de revendication sont activées indépendamment, après satisfaction de leurs portes opérationnelles.

## Conséquences

- Une connexion ne remplace jamais le contrôle d’autorisation ; les permissions doivent être appliquées côté serveur et alignées avec l’interface.
- Les accès publics et authentifiés doivent être testés pour les API de lecture, le profil, les revendications et l’administration.
- Les textes de confidentialité, la conservation/suppression, les preuves acceptées, les délais de traitement et les rôles nominativement habilités restent des travaux de mise en œuvre avant activation publique.
- Le [plan de continuité](../../05-suivi/PLAN_CONTINUITE_UI_SOCLE_BACKEND.md) suit les écarts techniques sans rouvrir les choix de principe ci-dessus.

## Références

- [Vision produit et feuille de route V2](../../01-produit/vision-et-feuille-de-route-v2.md)
- [Politique d’accès public et comptes](../../01-produit/politique-acces-public-et-comptes.md)
- [Architecture actuelle et données observées](../../02-architecture/architecture-et-donnees.md)
