# Décisions d’architecture

Chaque décision tient sur une page : contexte, options, choix, conséquences, statut et date. Un ADR
« Proposé » attend la validation du porteur, qui le reporte au journal des décisions (§A.7).
Utiliser le [modèle d’ADR](TEMPLATE.md) pour les nouvelles décisions.

| N° | Décision | Statut |
| --- | --- | --- |
| [0000](0000-derogation-gel-sprint0.md) | Dérogation au gel de la phase 0 pour le sprint 0 | Accepté le 28/11/2026 |
| [0001](0001-wagtail-headless.md) | Wagtail headless comme CMS (T-01) | Accepté le 01/12/2026 |
| [0002](0002-back-office.md) | Emplacement du back-office (T-02) | Accepté le 01/12/2026 |
| [0003](0003-stack.md) | Stack technique (T-03) | Accepté le 01/12/2026 |
| [0004](0004-monodepot.md) | Monodépôt et structure (T-09) | Accepté le 01/12/2026 |
| [0005](0005-langues.md) | Langues dans la structure (T-10) | Accepté le 01/12/2026 |
| [0006](0006-police-auto-hebergee.md) | Police Inter auto-hébergée | Accepté le 28/11/2026 |
| [0007](0007-apercu-headless.md) | Aperçu headless et routage provisoire | Accepté le 28/11/2026, provisoire jusqu’à L1 |
| [0008](0008-montee-next16.md) | Montée en Next.js 16 et Sentry 11 | Accepté le 01/12/2026 |
| [0010](0010-hebergement.md) | Hébergement (T-04) | Proposé |
| [0011](0011-mesure-audience.md) | Mesure d'audience (T-05) | Proposé |
| [0012](0012-prestataire-email.md) | Prestataire d'e-mail et de newsletter (T-06) | Proposé |
| [0013](0013-ia.md) | Intelligence artificielle en phase 1 (T-07) | Proposé |
| [0014](0014-affichage-score.md) | Affichage du score de fiabilité (T-08) | Proposé |
| [0015](0015-derogation-gel-lots.md) | Dérogation au gel pour les lots L1 à L5 | Accepté le 01/12/2026 ; périmètre collecte remplacé par 0018 |
| [0016](0016-routes-localisees.md) | Conservation des segments de rubriques localisés | Accepté le 10/12/2026 |
| [0017](0017-libelles-de-categories-de-taxonomie.md) | Libellés de catégories de taxonomie administrables en base | Accepté le 10/12/2026 |
| [0018](0018-frontiere-projet-collecte.md) | Frontière Africa-Chain / projet de collecte | Accepté le 16/12/2026 |
| [0019](0019-politique-acces-public-comptes.md) | Accès public, comptes et annuaire | Accepté le 16/12/2026 |

Les ADR 0010 à 0014 restent **proposés** : ils ne constituent pas des choix acceptés. L’ancienne proposition de prototype de collecte (ADR 0009) a été supprimée après le cadrage du 16/12/2026, qui place la collecte dans un projet séparé. L’ADR 0015 reste une décision acceptée pour ses règles de livraison et de configuration, mais les lots de collecte qu’il évoque ne sont plus dans le périmètre Africa-Chain. Certains ADR et plans historiques utilisent des états antérieurs ; les décisions encore utiles sont conservées avec leur statut et leur portée.

La [maquette v2](../../07-prototypes/maquette-v2/) est un prototype historique. Le plan directeur ne la considère pas comme une validation visuelle finale. Les valeurs par défaut du Compose local ne sont pas destinées à la production.
