# Risques de sécurité · 29 décembre 2026

Voir le [registre](critical-findings.md) pour les preuves, priorités et dépendances. Aucun test actif d’exploitation.

1. **Avant ouverture** — INF-01, SEC-01 et SEC-04. L’environnement local et l’hôte doivent être distingués. Les publications dev sont prouvées dans le fichier. Leur présence sur le serveur reste inconnue.
2. **Continuité et accès** — OPS-01 et APP-01. Les preuves de reprise concernent à la fois les données et les médias. La confidentialité des réponses de compte doit rester compatible avec une alerte interne en cas d’échec.
3. **Protection des flux** — SEC-02 et SEC-03. Les tests attendus portent sur l’indépendance des quotas et l’absence de paramètres sensibles dans les traces.
4. **Maintenance** — DEP-01 et SYS-01. Les versions résolues et le statut des mises à jour ne peuvent être déduits du seul état courant des services.

Aucun secret ni identité de connexion n’est requis dans les comptes rendus de validation.
