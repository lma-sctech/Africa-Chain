# Contrôles d’hôte

H1 indique SSH par clé et refus du mot de passe, du clavier interactif et de la connexion directe root dans les directives lisibles. Après un premier échec, sshd -T sous sudo confirme ces paramètres globaux avec trois tentatives maximum (D3). Les exceptions conditionnelles et l’ordre complet d’évaluation restent inconnus. Fail2ban est actif, sans confirmation des prisons ou sanctions. Le comptage des UID ordinaires ne recense ni intégralement les comptes techniques ni les privilèges (H2).

L’accès direct au socket est refusé (D1). La sortie sudo -l communiquée par le propriétaire indique une délégation administrative complète avec authentification. La consultation de la version du moteur avec sudo a réussi (D2). Aucun changement de groupe ni de permissions. Les droits des secrets du projet ne sont pas vérifiés. La configuration détaillée de sept conteneurs reste inconnue (D3).

Les index locaux listent sept mises à niveau. Aucun libellé security dans cette sortie. Cela ne certifie pas le niveau de correctifs. Le service de mise à jour a un dernier résultat positif malgré une erreur dans la fenêtre de 24 heures (H2, J1). Les sept entrées chrony coexistent avec une horloge synchronisée. Le nombre de tentatives SSH échouées ne se déduit pas du seul filtre Failed password. Suivi dans SYS-01 et SEC-04.

[Preuves SSH filtrées du 29 décembre 2026](../evidence/infrastructure/observations.md) · [Registre](../04-risks-and-recommendations/critical-findings.md)
