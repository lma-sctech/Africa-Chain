# Audit documentaire et identité de projet — 11 décembre 2026

## État retenu

La documentation de référence est regroupée sous `Documentations/documentations-actualisées/`. Les documents remplacés qui n’apportaient plus de décision ou de preuve utile ont été supprimés. Le plan courant, les ADR, l’architecture observée, le contrat API, les deux audits datés et le cadrage des sources restent présents.

Le nom du projet et du nouveau dépôt est **Africa-Chain**. Les identifiants techniques utilisent `africa_chain` ou `africa-chain` selon la convention du système.

## Nettoyage documentaire

- Les plans de phase et de sprint remplacés, anciennes consignes, audits ponctuels et notes de sources non vérifiées ont été supprimés.
- Leurs éléments encore utiles sont résumés dans le plan courant, l’architecture « as built » et la politique de sources.
- Les 18 ADR restent séparés pour préserver le statut et la traçabilité de chaque décision.
- La maquette v2 est conservée comme prototype non validé ; elle n’est pas une spécification de conception acceptée.
- Le rapport d’audit de complétude du 11 décembre est un constat daté, pas un état Git ou CI courant.

## Vérifications

- Les liens Markdown locaux ont été contrôlés après les déplacements et suppressions.
- Le corpus contient 30 fichiers Markdown dans le dossier réorganisé, 17 fichiers de prototype et un README d’entrée dans `Documentations/`.
- Les notes de sources supprimées n’étaient ni une liste autorisée, ni un registre opérationnel, ni une preuve d’implémentation.
- Cette réorganisation documentaire ne vaut pas validation fonctionnelle, juridique, visuelle ou de déploiement.

## Mise à jour du cadrage — 16 décembre 2026

- La vision produit V2 et l’ADR 0018 fixent le projet externe comme propriétaire de la collecte et du traitement automatisés ; Africa-Chain conserve l’édition, l’import manuel, la gouvernance et la publication dans le hub.
- L’ADR 0009, proposition de prototype de collecte désormais hors périmètre, a été supprimé. L’ancien lot de collecteurs a été retiré du plan actif et remplacé par une éventuelle intégration contractuelle.
- Le document `veille-et-sources.md` a été actualisé pour encadrer les sources éditoriales, les imports manuels et l’intégration externe ; son ancien cadrage de moteur de veille est obsolète.
- Les audits du 11 décembre sont conservés comme preuves historiques et signalés comme tels ; leurs recommandations résolues ne sont plus des tâches courantes.
