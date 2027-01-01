# Attribution des services

| Composant | État observé | Ce qui reste inconnu |
|---|---|---|
| Django / Wagtail | Un processus python, aucun gunicorn identifié (A2) | Application, révision, réponse HTTP, migrations et administration |
| Next.js | Pas de nom next-server dans le filtre. Plusieurs MainThread (S3, A2) | Identité du programme et routage |
| PostgreSQL / Redis | Six processus postgres et un redis-server (A2) | Affectation, connectivité, disponibilité logique, réplication et persistance |
| Celery / Beat | Aucun nom celery dans le filtre (A2) | Files, tâches en attente et dernier succès |
| Proxy et certificats | Aucune écoute TCP 80/443 dans N2 | Proxy distant, tunnel, publication par NAT et terminaison TLS |
| Stockage et IA | Processus rustfs et ollama dans S3 | Aucun lien applicatif établi |
| Supervision | Journaux système partiellement lisibles (J1) | APM, alertes, métriques, journaux applicatifs et redémarrages Docker |

Les quatre manifestes personnels lisibles mentionnent des services de collecte ou de proxy. Leur présence sur disque ne prouve ni leur exécution ni l’intégration SC-Hub. La règle de disponibilité du backend local est examinée dans OPS-02.

[Preuves SSH filtrées du 29 décembre 2026](../evidence/infrastructure/observations.md) · [Registre](../04-risks-and-recommendations/critical-findings.md)


Le [complément SC-Hub-1](sc-hub.md) précise les quatre services déclarés dans les fichiers distants, les huit unités de portée Docker et les limites de leur attribution.
