# Charte documentaire

## Source de vérité

- Le code, la configuration, les migrations et les contrats exécutables décrivent le comportement implémenté.
- Les ADR consignent les choix acceptés. Une proposition d’ADR n’est pas une décision.
- Le plan directeur décrit l’ordre du travail, les dépendances, les critères de sortie et l’état suivi.
- Les documents de cadrage décrivent une intention tant que leur implémentation n’est pas corroborée par le dépôt.
- Les archives préservent l’historique et ne remplacent jamais les références actives.

## Étiquettes de statut

Tout document qui formule des exigences ou des constats doit indiquer, dès le début, son statut parmi :

- **Actuel / vérifié** : corroboré par le code ou par une preuve datée.
- **Décidé** : accepté dans un ADR ou explicitement par le responsable produit.
- **Proposé** : option à arbitrer ; ne pas la présenter comme comportement acquis.
- **À vérifier** : information dont la preuve ou l’actualité manque.
- **Historique / archivé** : trace conservée, sans valeur de suivi courant.

## Règles de preuve

- Dater les observations variables et préciser l’environnement, la branche ou le commit quand ils sont connus.
- Séparer le résultat observé de son interprétation et de la recommandation.
- Ne pas extrapoler un contrôle local en validation CI, revue humaine, acceptation produit ou disponibilité en production.
- Pour les nombres, sources externes, versions, statuts Git et états de déploiement, fournir une référence vérifiable et sa date.
- Décrire les limites du contrôle. Une liste de tests ne prouve que les chemins effectivement testés.
- En cas de contradiction, la signaler et l’inscrire au suivi ; ne pas choisir silencieusement une valeur.

## Types de documents

| Type | Emplacement | Contenu attendu |
| --- | --- | --- |
| Ligne directrice / spécification | `01-produit/` | Objectif, périmètre, règles, décisions liées, critères d’acceptation |
| Architecture / modèle | `02-architecture/` | État observé, diagrammes utiles, composants, flux, limites et sources dans le dépôt |
| Contrat API | `03-contrats/` | Routes, schémas, erreurs, locales, pagination, authentification et tests |
| Décision | `04-decisions/adr/` | Un ADR numéroté, daté, avec statut et conséquences |
| Plan / audit / preuve | `05-suivi/` | Résultat daté, périmètre, preuves, limites, actions et propriétaire si connu |
| Référentiel métier | `06-referentiels/` | Définitions, provenance, état de validation et fréquence de révision |
| Maquette | `07-prototypes/` | Fichiers source et avertissement explicite sur son niveau de validation |
| Procédure d’exploitation | À créer sous `02-architecture/runbooks/` lorsqu’un déploiement réel existe | Préconditions, étapes reproductibles, récupération et vérification |

## Maintenance et rangement

- Garder un seul plan actif et un seul index documentaire.
- Conserver les ADR acceptés comme historique immuable ; les remplacer par un ADR successeur plutôt que réécrire le choix historique.
- Ne conserver un document remplacé que s’il apporte une décision, une preuve ou une provenance utile. Supprimer les brouillons redondants ou obsolètes après transfert de leurs éléments utiles et noter le nettoyage dans l’audit documentaire.
- À chaque déplacement, réparer les liens Markdown et mettre à jour les index.
- Ne créer un document de procédure ou d’exploitation qu’à partir d’un processus réellement disponible.
- Réviser les faits instables à chaque audit qui les réutilise. Retirer d’une référence active tout fait invérifiable et le marquer « à vérifier ».
