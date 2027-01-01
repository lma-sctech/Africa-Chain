# SC-Hub-1 — Validé avec réserve

**30 décembre 2026. Le parcours de découverte et d’analyse multisite a réussi deux fois de suite sur la version finale.** La dernière campagne a chargé le fichier de l’agent installé sur Sc-hub, analysé six pages réparties sur deux sites synthétiques et produit deux synthèses en 7 min 25 s. Les huit appels réels ont répondu HTTP 200 avec fin normale. Les neuf scénarios du plan sont validés dans le [périmètre testé](06-multisite-validation-report.md).

## Ce qui a été corrigé

Le premier essai a atteint le plafond de contexte de 4 096 tokens avec une réponse HTTP 200 tronquée. Les premières corrections ont raccourci la génération, mais le modèle pouvait encore inventer des rubriques ou omettre des titres. La version installée refuse les réponses incomplètes et vérifie les choix de synthèse avant de restituer les titres, extraits et sélecteurs. Les observations sont séparées des hypothèses. Le [journal des corrections](07-corrections-and-regressions.md) indique la sauvegarde et les modalités de retour arrière.

La dernière paire de relectures historiques, D5 et D6, a produit huit réponses complètes sur huit. Les titres, extraits et sélecteurs correspondent aux trois pages lors de chaque relecture. Le refus simulé sur la deuxième page a été correctement signalé. **La cause du HTTP 400 historique reste inconnue** faute de reproduction et de corps de réponse exploitable. La troncature et le refus local pour taille excessive sont deux incidents distincts.

## Réserves et suite

- Les deux sites sont isolés et synthétiques. Le test ne confirme pas le trajet réseau de collecte externe, le comportement du premier site historique qui avait retourné zéro page, ni une compatibilité générale avec des sites tiers.
- Les commentaires libres et les hypothèses de Qwen restent soumis à relecture. La synthèse propose une priorité de contrôle. Elle n’autorise aucune collecte.
- La mémoire est à surveiller pendant les longues séries. Un relevé a montré 171 Mio disponibles et un autre 2 459 Mio de swap utilisés. Après expiration naturelle du modèle, les relevés ont montré entre 5 752 et 5 817 Mio disponibles. À la fin de la dernière campagne, 933 Mio disponibles et 806 Mio de swap utilisés. Conserver le traitement séquentiel et mesurer la stabilité avant d’augmenter le nombre de sites.
- Le programme du conteneur temporaire a confirmé sa fermeture et aucun processus correspondant ne subsistait au contrôle final. Le conteneur avait été lancé avec suppression automatique. Les services existants n’ont pas été redémarrés.
- Sur les 19 fichiers sources et historiques suivis, 18 sont inchangés et seul sc-hub-agent.py correspond à la copie corrigée installée en remplacement. Les campagnes historiques sont intactes. Aucun code Africa-Chain modifié.

**Décision proposée** — Poursuivre les essais autonomes de SC-Hub-1 sur un corpus contrôlé plus varié. Garder le raccordement à Africa-Chain différé.

[Mesures vérifiées](evidence/verification.json) · [Suivi des étapes](00-execution-tracker.md) · [Diagnostic du 400](05-http400-diagnostic.md)
