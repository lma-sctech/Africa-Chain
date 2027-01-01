# 06 — Guide de l’agent qui développe le client SC-Hub-1

**Statut : consigne proposée pour un futur agent client.** La passerelle cible n’existe pas encore. N’implémente pas contre des routes supposées actives; attends l’OpenAPI approuvée et un environnement de test.

## Mandat du client

Construire dans SC-Hub-1 un adaptateur sortant vers Africa-Chain, seulement depuis un composant serveur confidentiel. Le navigateur intégré, Ollama et l’application locale ne doivent pas connaître le secret Africa-Chain. Conserver dans SC-Hub-1 sa base, ses fichiers d’origine et son historique complet. Envoyer à Africa-Chain uniquement les champs approuvés par le contrat.

## Interdictions

- Aucun accès direct aux tables, identifiants, réseau privé ou ports PostgreSQL Africa-Chain.
- Ne pas employer ses sessions de membre, comptes CMS, basic auth ou jetons de prévisualisation.
- Ne pas intégrer de secret HMAC/client dans JavaScript, navigateur intégré, binaire distribué ou fichier projet utilisateur.
- Ne pas supposer l’existence de /api/integrations/v1/ tant que le backend n’a pas livré le contrat OpenAPI.
- Ne pas marquer un article accepté, revu ou publié après un simple HTTP 200/202.
- Ne pas retransmettre prompts internes, chain-of-thought, cookie, page HTML non nettoyée, fichier source ou donnée personnelle sans champ/autorisation explicite.
- Ne pas réessayer en boucle 400/401/403/409/422.
- Ne pas traduire ou catégoriser automatiquement un article en l’absence de règle confirmée.

## Identité et version documentaire

Pour chaque enregistrement collecté, dériver et conserver un external_id stable dans SC-Hub, distinct d’un titre, URL mutable, slug ou hash seul. Utiliser un source_id accordé et enregistré par Africa-Chain. Incrémenter version seulement quand le document source extrait change selon la règle de canonicalisation convenue. Garder job_id comme référence de corrélation, pas comme identifiant article.

Le calcul d’empreinte doit suivre la spécification finale: UTF-8, normalisation Unicode, fins de lignes, espaces et règles sur le texte. Ne pas improviser la normalisation côté client. Calculer SHA-256 des fichiers bruts avant transmission.

## Production du payload

1. Capturer les champs source (titre, auteur, éditeur, URL, langue, dates, section) avec une provenance connue.
2. Conserver séparément le texte source extrait, le résumé fourni par le site et les suggestions générées par Ollama.
3. Annoter chaque catégorie/mot-clé avec son origine et la confiance seulement si le contrat final l’exige.
4. Ne transmettre le corps intégral que lorsque source et politique autorisent explicitement la collecte, conservation et utilisation envisagée.
5. Transmettre des dates RFC 3339 avec offset/timezone; ne pas convertir une date locale inconnue en UTC arbitraire.
6. Produire du texte brut encodé UTF-8, longueur conforme aux limites publiées; retirer scripts/éléments actifs, sans altérer silencieusement le contenu.
7. Pour chaque document, utiliser l’endpoint upload et son identifiant de retour; ne pas donner à Africa-Chain seulement une URL à aspirer.
8. Refuser les champs Africa-Chain (état, page CMS, taxon confirmé, note éditeur, publication); le serveur calcule et assigne ces valeurs.

Le contrat et les deux schémas de référence dans ce dossier restent **proposés** jusqu’à acceptation/version publiée. L’agent doit synchroniser la validation client uniquement depuis une version OpenAPI/JSON Schema réellement livrée.

## Transport et reprises

Après publication du contrat:

- signer les octets exacts envoyés selon le canon défini par Africa-Chain; les proxys ne doivent pas recomposer le corps entre hash et émission.
- envoyer Idempotency-Key stable pour chaque tentative d’une même opération, X-Request-ID unique/corrélable et version explicite.
- considérer 202 comme « persistance/réception confirmée, suite en attente »; poller status à la cadence/limite publiée.
- sur timeout sans réponse, renvoyer la même requête/clé; une réponse réseau perdue ne prouve pas l’échec du serveur.
- sur 429 ou 5xx, respecter Retry-After et backoff exponentiel avec jitter; plafonner les essais et rendre l’opération à l’utilisateur en état « à reprendre ».
- sur 409, consulter l’état; ne jamais changer le numéro de version pour contourner un conflit sans comparer les hashes.
- sur 400/403/413/415/422, afficher une erreur contextualisée et actionnable; corriger la donnée ou demander une intervention.
- stocker request_id, integration_id, version et dernier état; ne pas stocker la signature ou le secret dans les logs.

Ne pas envoyer un webhook retour tant qu’il n’est pas dans le contrat accepté. En V1, l’interrogation d’état est plus simple à sécuriser et dépanner.

## États à montrer dans SC-Hub

- **Transmis / reçu** : Africa-Chain confirme la persistance (received).
- **Accepté techniquement** : vérification automatique passée; cela ne vaut pas licence ni accord éditorial.
- **À revoir** : boîte de réception Africa-Chain.
- **Publié** : uniquement état de publication explicitement renvoyé par status après action Wagtail.
- **Refusé / échec / retrait demandé / retiré** : conserver motif/code et distinguer décision éditoriale, erreur transport et notification de source.

Le client ne doit pas déduire published du fait que l’article existe dans sa propre base ou qu’il a reçu un reçu.

## Classification et langues

Demander à Africa-Chain la liste courante des valeurs taxonomiques par le contrat public /api/v1/taxonomy/ ou par une future version intégration dédiée. La liste de kinds du dépôt ne constitue pas une liste de termes. Envoyer catégories comme suggestions seulement; conserver le libellé source original. N’inventer ni slug ni catégorie. Langues de pages configurées actuellement : fr/en/ar; les autres langues nécessitent une décision ou une étape de traduction.

## Tests attendus côté SC-Hub

- golden tests contractuels pour payload JSON et empreintes.
- répétition même requête après timeout sans doublon.
- version nouvelle, version identique avec hash différent, version ancienne et conflit.
- clés expirées/rotées, signature et horloge incorrectes; secret absent du frontend/build/logs.
- connexion interrompue, 429, 5xx, 403 et erreur de validation.
- texte multilingue/Unicode, URL, dates et fichiers vérifiés aux limites contractuelles.
- statut reçu/accepté/rejeté/publié affiché sans confusion et sans accès à un brouillon privé.

## Références à garder synchronisées

1. [Contrat d’intégration proposé](02-contrat-integration-sc-hub.md).
2. [Mapping de champs et taxonomies](03-mapping-donnees-taxonomies.md).
3. [Sécurité et frontière de réseau](04-securite-et-architecture.md).
4. [Plan et portes d’ouverture](05-plan-implementation.md).
5. [État de code Africa-Chain audité](01-etat-des-lieux-africa-chain.md).
