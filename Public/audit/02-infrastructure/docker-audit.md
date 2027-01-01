# Docker

D1 confirme le service actif, le client 29.10.2 et Compose v5.8.1. La session sudo authentifiée du 29 décembre à 23:01 UTC a confirmé un moteur 29.10.2 (D2). Le contexte sélectionné est celui par défaut. Le socket en mode 0660 a refusé docker ps -a. La seconde session authentifiée a permis un inventaire partiel (D3). Les ponts réseau et docker-proxy corroborent l’usage de conteneurs (N1, A2).

| Contrôle demandé | Résultat sur l’hôte | Référence locale uniquement |
|---|---|---|
| Conteneurs actifs, arrêtés, images et redémarrages | 8 actifs, aucun arrêté, compteurs de redémarrage à zéro, 11 entrées d’images | docker-compose.yml, six services. Seul worker déclare unless-stopped |
| Volumes, persistance et réseaux | 4 volumes et 9 réseaux, associations incomplètes | postgres_data, frontend_node_modules, frontend_next, montages des sources et script SQL en lecture seule |
| Utilisateurs, privilèges, capacités et socket monté | Mode privilégié désactivé sur les huit. Seule la passerelle Tor a fait l’objet d’une lecture détaillée, sans montage du socket détecté | Dockerfile prod backend et frontend basculent sur des comptes non root. Aucun montage du socket dans Compose |
| Limites CPU/RAM et santé | Quatre limites mémoire explicites et quatre valeurs nulles. Sonde de la passerelle Tor positive, sept états de santé inconnus | Aucune limite explicite dans Compose. Sondes db, redis et backend |
| Dépendances et publication | Réseau hôte observé uniquement | Backend après db et redis sains, worker après backend sain, frontend après démarrage backend |

INF-01 détaille les éléments à obtenir via un inventaire filtré. Les métadonnées complètes de conteneurs peuvent contenir des secrets et ne font pas partie du livrable.

[Preuves SSH filtrées du 29 décembre 2026](../evidence/infrastructure/observations.md) · [Registre](../04-risks-and-recommendations/critical-findings.md)


Le [complément SC-Hub-1](sc-hub.md) précise les quatre services déclarés dans les fichiers distants, les huit unités de portée Docker et les limites de leur attribution.
