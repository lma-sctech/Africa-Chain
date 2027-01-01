# 04 — Sécurité et architecture de la passerelle

**Statut : recommandations proposées.** Le dépôt a une API membre à sessions et un workflow CMS; il n’a ni API d’intégration, ni identité machine, ni gateway documenté. Les contrôles décrits ici doivent être conçus et testés avant d’autoriser une source réelle.

## 1. Frontière système

    Navigateur / collecte Ollama
          │
          ▼
    SC-Hub-1 backend + base + fichiers opérationnels
          │ HTTPS + identité service signée, scopes limités
          ▼
    Africa-Chain /api/integrations/v1/
          │ validation + identifiant idempotent + boîte de réception
          ▼
    PostgreSQL Africa-Chain — états et versions d’import
          │ action explicite d’un réviseur
          ▼
    brouillon Wagtail → rédacteur → workflow éditeur-publicateur → page live

Cette frontière interdit accès direct à PostgreSQL Africa-Chain, tunnel DB, partage de volume, réplication de tables métier, identifiant utilisateur superuser ou mot de passe CMS. La synchronisation se fait uniquement sur HTTPS par le contrat versionné. Les bases et fichiers originaux de SC-Hub-1 restent indépendants.

## 2. Authentification interservices

### Proposition cible

Utiliser une identité dédiée par installation SC-Hub-1, autorisée seulement à soumettre articles, documents et événements source. Proposition sans nouvelle dépendance obligatoire : signature HMAC-SHA256 par requête:

- Identifiant de clé non secret, timestamp UTC, nonce aléatoire, méthode, chemin complet encodé et SHA-256 du corps composent la chaîne canonique.
- En-têtes proposés : X-Integration-Key-Id, X-Integration-Timestamp, X-Integration-Nonce, X-Content-SHA256, X-Integration-Signature.
- La signature est comparée en temps constant. Écart d’horloge maximal proposé : cinq minutes; nonce enregistré atomiquement en cache partagé avec expiration afin de rejeter les rejeux.
- TLS requis en production; rotation par chevauchement bref ancienne/nouvelle clé; révocation immédiate et alerte.
- Le secret est stocké côté serveur SC-Hub dans un secret manager et côté Africa-Chain en secret manager/configuration protégée; jamais dans Git, JavaScript navigateur, image client, logs ou base en clair.

Ce schéma doit faire l’objet d’une revue sécurité avant d’être figé. Alternatives acceptables après arbitrage : OAuth2 client credentials avec serveur d’autorisation maintenu, ou mTLS géré par l’infrastructure. Aucun de ces mécanismes n’est fourni par le code actuel.

### Risque d’application locale

SC-Hub-1 est décrit avec navigateur intégré et utilisateur local, mais son architecture serveur n’est pas précisée. Un secret partagé embarqué dans un exécutable de bureau peut être extrait et cloné. Si le produit est local-only, ne pas y intégrer de clé durable Africa-Chain : utiliser un backend SC-Hub confidentiel comme relais, ou définir un flux d’autorisation utilisateur à portée limitée. Cette décision est bloquante avant livraison du client.

Ne pas réutiliser le cookie de session membre, Basic Auth, session d’éditeur ou jeton preview. Les comptes interservices et comptes éditoriaux doivent avoir des audiences/scopes séparés.

## 3. Autorisation, validation et abus

- Autoriser chaque clé à un source_id, environnement et scopes explicitement enregistrés. Interdire lecture de sources tierces et toute mutation du CMS/annuaire.
- Toutes les routes à mutation doivent vérifier signature, horodatage, nonce, taille et type média avant désérialisation métier.
- Schéma fermé et versionné, champs inconnus refusés; chaînes bornées, dates avec zone, URL HTTP(S), enum/identifiant taxonomique contrôlé, validation MIME et hash des fichiers.
- Limites de taille, nombre de documents, taille décompressée et cadence configurables avant mise en production. La compression ne doit pas permettre une décompression excessive.
- Limiteur de débit par source et chemin, plus limites globales; 429 avec Retry-After. Le dépôt n’a pas de limiteur pour les vues annuaire; les comptes seuls disposent de throttles scoped.
- Idempotence en base et contraintes uniques; protection concurrente transactionnelle. Le cache Redis peut aider à rejeter un nonce court, mais la base doit demeurer la source d’idempotence métier.
- Ne jamais fetch côté serveur les URLs originales, canoniques ou de pièces jointes. Cela évite SSRF, redirections vers réseau privé et DNS rebinding. Si un jour un fetch est indispensable, le concevoir comme sous-système isolé avec allowlist, résolution/IP vérifiée et limites.
- Ne pas exécuter HTML, JavaScript, documents ou instructions du LLM. L’extraction/sanitisation ne remplace ni antivirus ni revue éditoriale.

## 4. Fichiers et documents

Transférer le binaire vers un endpoint authentifié et utiliser un identifiant d’upload interne dans la requête article. Vérifier taille réelle, checksum recalculé, type MIME détecté, extension, nom de fichier normalisé, archives et scan anti-malware. Stocker en zone privée/quarantaine avec clé générée côté serveur; empêcher toute publication directe. Définir chiffrement, sauvegarde, résidence, accès, rétention et purge. Un Document Wagtail ne sera créé ou lié qu’après les contrôles et une action éditoriale autorisée.

Le modèle actuel ne relie aucun Document Wagtail à NewsPage/ResourcePage. Ne pas présumer que MEDIA_ROOT local ou la bibliothèque d’images est une infrastructure de stockage production. Ne pas transformer un document joint en cover_image automatiquement.

## 5. Erreurs, journalisation et reprise

- Générer request_id à l’entrée et integration_id stable par version; retourner ces identifiants au client.
- Journaliser source_id, route, code HTTP, latence, état, hash, octets et identifiants de corrélation. Éviter corps article, cookies, signature complète, secrets, prompts, notes éditoriales et données personnelles inutiles.
- Utiliser codes d’erreur stables; distinguer erreur de validation non réessayable, authentification/autorisation, conflit idempotence et indisponibilité temporaire.
- Après persistance transactionnelle, répondre 202; le client peut interroger l’état. L’accusé de réception ne doit pas attendre ni signifier publication.
- Si le traitement devient asynchrone, utiliser une outbox transactionnelle puis Celery; le broker Redis seul ne remplace pas l’enregistrement durable. Le worker et les tâches génériques existent en configuration, mais aucun pipeline d’import n’existe.
- Reprises exponentielles avec jitter côté client pour 429/5xx/timeout, même clé idempotente pour le même payload, arrêt et alerte sur 4xx permanents. Aucun retry infini.
- Ajouter un journal d’audit des changements de statut/versions par acteur, horodatage et motif. Séparer les événements techniques du contenu.

## 6. Données et confidentialité

Avant toute source réelle, préciser base de traitement, droits de collecte/extraction/réutilisation, finalités, texte intégral vs extrait, information d’auteur/personne, rétention, purge, export et localisation d’hébergement. Les champs quality/confidence ne doivent pas produire de score public.

Conserver le minimum utile à Africa-Chain : snapshot de contenu nécessaire à la revue, provenance, version/hash, état, refs de job/document, décisions et audit. SC-Hub conserve l’historique exhaustif de collecte. Établir une durée de rétention différente pour données rejetées, publiées, fichiers quarantainés et métadonnées de sécurité. Les durées sont **à décider**, pas inventées ici.

## 7. Contrôles avant ouverture

- HTTPS/certificats, secret manager, rotation/révocation testées.
- tests de signature, horodatage, rejeu, scopes, source désactivée et environnements isolés.
- validation de schéma, taille, type, unicode, date, URL malveillante, payload surdimensionné et erreurs sans fuite.
- tests de doublons concurrents, répétition réseau, version inférieure, nouvelle version et rollback transactionnel.
- fichiers contrôlés en quarantaine, hash incorrect, MIME trompeur, antivirus indisponible et purge.
- logs vérifiés comme expurgés; alerte, métrique, restauration et procédure de reprise définies.
- menace SSRF, XSS, injection de prompt, sur-autorisation, exposition de brouillon, fuite de données et abus de fréquence revue par sécurité.
