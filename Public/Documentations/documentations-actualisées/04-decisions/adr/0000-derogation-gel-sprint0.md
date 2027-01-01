# 0000 — Dérogation au gel de la phase 0 pour le sprint 0

- **Statut :** Accepté le 28/11/2026 (décision D-1 du porteur)
- **Date :** 28/11/2026

## Contexte

Le plan de phase 0 gelait le code et la maquette jusqu'à la revue de porte 0 → 1. Un socle
technique a pourtant été produit en avance, puis audité et jugé « non validé ». Les anciens
rapports et plans ont été supprimés lors du nettoyage documentaire ; le statut actuel du socle
est évalué dans le [dernier audit de complétude](../../05-suivi/audit-plan-continuite-2026-12-11.md).

## Options

1. Conserver le gel. Le code reste alors non suivi, la CI ne tourne jamais et le risque de perte demeure.
2. Lever le gel pour le seul sprint 0, sur une branche dédiée, sans fusion automatique.
3. Lever le gel pour l'ensemble du développement.

## Choix

Option 2. Le travail se fait sur la branche `sprint0/socle`. Les commits, le push de cette branche
et la pull request vers `main` sont autorisés. **La fusion est faite par un humain.**

## Conséquences

- Le périmètre se limite aux critères de fin du sprint 0 (plan de développement §3.2).
  Aucun lot fonctionnel (L1 et suivants) n'est commencé.
- `claude-engineering/`, `Documentations/` et `maquette-v2/` ne sont pas modifiés.
- Le porteur reporte cette dérogation au journal des décisions (§A.7).
