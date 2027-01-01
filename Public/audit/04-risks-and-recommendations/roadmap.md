# Feuille de route · 29 décembre 2026

Les [fiches détaillées](critical-findings.md) donnent les dépendances et preuves. Les étapes suivantes sont proposées, aucune intervention effectuée.

## P0 · Immédiat

Aucun élément classé critique sur les preuves disponibles. Réévaluer si une exposition de données ou une perte en cours est confirmée.

## P1 · Avant validation du déploiement

- **INF-01** — Distinguer explicitement les services de collecte SC-Hub-1 de la cible web Africa-Chain. Obtenir un inventaire filtré des états, références immuables d’images, ports, montages et révision.
- **OPS-01** — Obtenir la preuve de sauvegarde conjointe base et médias et le rapport d’un exercice isolé respectant les objectifs de reprise.
- **SEC-01** — Vérifier un manifeste de production dédié, images prod, courrier réel, migrations contrôlées et liste minimale de ports.
- **SEC-04** — Faire rapprocher règles effectives, routage public, certificats et ports publiés de la liste des flux autorisés.
- **APP-01** — Conserver les réponses de confidentialité, tracer les échecs sans données personnelles, prévoir reprise et test de panne SMTP.

**Critère de sortie** — L’exploitation fournit la correspondance environnement, images et révision, la matrice des flux et la preuve de restauration. Le parcours de courrier dégradé est testé.

## P2 · Fiabilisation technique

- **DB-01** — Restreindre les choix et valider la catégorie pour chaque chemin d’écriture. Tester un taxon non géographique.
- **API-01** — Déclarer les trois paramètres, leurs valeurs admises et erreurs, régénérer le client et vérifier la parité en CI.
- **UI-01** — Décider de l’unicité par langue ou conserver le chemin hiérarchique. Tester doublons et slugs réservés.
- **OPS-02** — Séparer vivacité et aptitude à servir. Tester en environnement isolé les indisponibilités de la base et du courtier.
- **SEC-02** — Vérifier en recette la distinction de deux clients et fixer la politique d’identité au niveau du proxy de confiance.
- **SEC-03** — Vérifier la suppression des paramètres dans tous les journaux et tester expiration et absence de cache partagé.
- **DEP-01** — Associer à chaque image un inventaire de versions résolues et un bilan de dépendances daté. Définir une politique de verrouillage.
- **SYS-01** — Distinguer erreurs de démarrage et récurrences puis vérifier la classification des mises à jour avec des index validés.

**Critère de sortie** — Les tests de contrat, de droits, de routage et de disponibilité passent en recette. Les versions et la revue des journaux sont rattachées à la livraison.

## P3 · Optimisations et évolutions

- **UI-02** — Confirmer la langue attendue puis tester les trois aperçus, dont le sens RTL.
- **UI-03** — Vérifier le HTML de deux articles publiés et définir des titres propres aux pages si nécessaire.
- **QUAL-01** — Mutualiser les règles si leur évolution est commune et isoler les étapes de configuration sous tests d’idempotence.
- **PERF-01** — Mesurer latence et plans sur données synthétiques avant de décider d’un index.

**Critère de sortie** — La rédaction valide les aperçus et métadonnées. Les mesures de performance et tests de non-régression justifient les changements.
