# 02 — Contrat d’intégration SC-Hub-1 → Africa-Chain

**Statut : proposé, non implémenté.** Les routes et schémas ci-dessous ne sont pas disponibles sur l’API actuelle. Ils constituent un contrat cible de version 1 à valider avant développement. Le préfixe demandé, /api/integrations/v1/, est indépendant des routes publiques /api/v1/ et de l’API Wagtail /api/v2/.

## 1. Principes du contrat

1. Un seul article/version et un seul émetteur logique par requête. Les lots volumineux seront découpés par SC-Hub-1.
2. SC-Hub-1 fournit son identifiant stable de document, identifiant de source, numéro de version et empreinte. Africa-Chain calcule également une empreinte de la charge reçue.
3. Le contenu reçu demeure une proposition en boîte de réception. Aucun endpoint public de l’intégration ne crée ou ne publie directement une page Wagtail.
4. Les informations source, les propositions LLM et les enrichissements Africa-Chain sont dans des objets distincts. Le client ne peut pas écrire les champs éditoriaux internes.
5. Le texte intégral et les documents ne sont envoyés que si leur transmission, conservation et réutilisation ont été autorisées pour la source.
6. Date/heure en RFC 3339 avec fuseau obligatoire; les horodatages sont convertis en UTC côté API.
7. Toutes les mutations portent un Idempotency-Key UUID, en-tête de corrélation et empreinte SHA-256 du corps.

Le schéma complet du corps proposé est [article-import.schema.json](schemas/article-import.schema.json); celui des réponses est [integration-response.schema.json](schemas/integration-response.schema.json).

Le schéma draft fixe des limites de proposition — 250 000 caractères par corps, 25 MiB par fichier et 20 documents — uniquement pour fournir des bornes de départ. Ces valeurs ne sont pas des capacités testées ou observées dans Africa-Chain; elles nécessitent mesure de charge, revue sécurité et approbation avant de devenir le contrat V1.

## 2. Objet article proposé

| Groupe | Champs proposés | Autorité/provenance |
| --- | --- | --- |
| Version de contrat | schema_version | SC-Hub fixe la version du schéma, par exemple 1.0.0. Versionner le contrat séparément de la version du document. |
| Identité externe | external_id, version | Générés/stabilisés par SC-Hub-1; source_id est attribué lors de l’enregistrement du client interservice. |
| Source | source.id, source.name, source.url, source.canonical_url | Éléments déclarés par SC-Hub à partir du site et de son processus d’extraction. Africa-Chain conserve leur valeur comme provenance, sans les assimiler à une source vérifiée. |
| Contenu source | title, subtitle, body, summary, author, publisher, section, language, content_type, published_at, modified_at | Valeurs lues de la page source ou extraites par le collecteur. Le schéma identifie la nature/provenance; le réviseur reste responsable de l’exactitude. |
| Collecte | collected_at, job_id | Références opérationnelles SC-Hub; pas d’historique complet de navigateur, prompts, captures ou fichiers internes. |
| Propositions LLM | keywords, categories, extraction metadata, confidence, quality flags | Suggestions seulement; conserver le nom/version modèle, version de prompt et heure, jamais secret ou chaîne de pensée. |
| Documents | document_id, nom, MIME, taille, empreinte | Référence à un upload réussi par une route dédiée. Un URL source ne déclenche pas de téléchargement par Africa-Chain. |
| Empreintes | content_sha256, sha256 des documents | Calcul SHA-256 sur les octets ou forme canonique explicitement définie. L’empreinte reçue ne remplace pas le calcul serveur. |
| Droits | authorization_status, policy_reference | Déclaration technique de la source/autorisation. Elle ne constitue pas une preuve juridique par elle-même. |
| Africa-Chain | import_id, état de revue, décisions, Taxon associés, page Wagtail, auteur éditorial | Produits exclusivement par Africa-Chain; interdits dans la charge entrante. |

Le corps de la proposition est du texte brut normalisé UTF-8. Le HTML arbitraire ne doit pas être rendu sans traitement de sécurité. Langue du contenu et locale éditoriale ne sont pas confondues. La conversion en Wagtail se limite aux locales réellement configurées ou passe par une étape de traduction validée.

## 3. Endpoints proposés

Toutes les routes ci-dessous sont **à construire**. Les exemples utilisent JSON pour les métadonnées. Le transfert binaire est séparé des références de l’article afin de contrôler taille, type, empreinte et quarantaine.

### 3.1 Créer ou transmettre une nouvelle version

**PUT /api/integrations/v1/articles/{source_id}/{external_id}**

Accepte une nouvelle identité documentaire ou une version supérieure de l’article connu. Le PUT est idempotent par source_id + external_id + version + payload hash. En-têtes requis : Authorization signé, Idempotency-Key, X-Request-ID, Content-Type application/json.

Le source_id dans le chemin doit être résolu à partir de l’identité authentifiée et le champ source.id du corps doit correspondre. Ne jamais considérer la valeur auto-déclarée dans le JSON comme autorisation.

- **202 Accepted** : nouvelle version enregistrée en état received; révision éditoriale à venir.
- **200 OK** : répétition identique; retourne l’enregistrement déjà connu sans nouvelle version ni doublon.
- **400** corps JSON invalide; **401** signature absente/invalide; **403** source désactivée, périmètre refusé ou autorisation de contenu insuffisante; **409** version incohérente/conflit; **413** corps trop volumineux; **415** type de média refusé; **422** validation métier impossible; **429** limite dépassée; **503** indisponibilité transitoire.

Exemple réduit (charge complète conforme au JSON Schema) :

    {
      "schema_version": "1.0.0",
      "external_id": "article-2026-0042",
      "version": 1,
      "source": {
        "id": "site-example",
        "name": "Source déclarée",
        "url": "https://example.org/actualites/42",
        "canonical_url": "https://example.org/actualites/42"
      },
      "content": {
        "title": "Titre fourni par la source",
        "subtitle": null,
        "body": "Texte transmis si la réutilisation a été autorisée.",
        "summary": null,
        "author": null,
        "publisher": "Source déclarée",
        "section": "Actualités",
        "language": "fr",
        "content_type": "article",
        "published_at": "2026-12-01T10:00:00Z",
        "modified_at": null,
        "content_sha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
      },
      "collection": {
        "job_id": "job-01JEXAMPLE",
        "collected_at": "2026-12-17T12:00:00Z"
      },
      "extraction": {
        "method": "browser-assisted-llm",
        "model": "local-model-id",
        "prompt_version": "extract-v1",
        "generated_at": "2026-12-17T11:59:00Z",
        "confidence": 0.91,
        "quality_flags": []
      },
      "keywords": [],
      "categories": [],
      "documents": [],
      "rights": {
        "authorization_status": "authorized",
        "policy_reference": "source-policy-42"
      }
    }

Cet exemple est fictif et n’est ni une source ni une autorisation réelle. Les valeurs et l’autorité juridique ne doivent pas être copiées telles quelles.

### 3.2 Consulter le traitement

**GET /api/integrations/v1/articles/{source_id}/{external_id}/status?version={n}**

Retourne uniquement l’identifiant de réception, version, état, horodatage, identifiants de corrélation et erreurs actionnables non sensibles. Ne retourne ni notes internes, ni identité nominative du réviseur, ni jetons, ni autre contenu éditorial.
L’état s’applique à la version demandée/courante. La réponse expose séparément published_version et published_at, car une nouvelle version peut être en revue/rejetée pendant qu’une version antérieure reste live.

### 3.3 Transmettre un document

**POST /api/integrations/v1/documents**

Requête multipart autorisée par périmètre de source; champs : fichier, document_id externe, nom, MIME annoncé, taille déclarée, SHA-256, source URL d’origine informative. Le serveur vérifie taille réelle, type détecté, empreinte et antivirus/quarantaine avant émission d’un document_id interne. La route retourne **201** si le document est accepté en quarantaine ou **202** si scan asynchrone; l’article ne référence que l’identifiant interne. Ne pas faire de fetch serveur vers une URL fournie.

Limites de fichiers, stockage, antivirus et échéance de quarantaine restent à définir avant d’exposer cet endpoint. Aucun upload de ce type n’existe dans le dépôt actuel.

### 3.4 Signaler le retrait ou la correction à la source

**POST /api/integrations/v1/articles/{source_id}/{external_id}/source-events**

Corps proposé : event_id stable, event_type modified ou withdrawn, observed_at, reason_code contrôlé, version source facultative. Une répétition d’event_id est sans effet. Un retrait source devient **withdrawal_requested** en revue interne; il ne dépublie pas automatiquement une page live.

### 3.5 Erreurs et support de reprise

GET status expose le dernier état et un code d’erreur stable, pas un endpoint libre d’accès au journal de logs. Les erreurs par champ renvoient JSON Pointer, code stable, message bref et request_id. Les journaux détaillés restent côté Africa-Chain, expurgés et à rétention configurée. Un statut failed est interrogeable; le client renvoie ensuite la même clé idempotente ou une nouvelle requête selon le code de reprise.

## 4. Idempotence, versions et déduplication

1. Clé canonique : (source_id, external_id); contrainte unique en base proposée.
2. Pour une identité/version donnée, même empreinte effective : renvoyer l’état existant et ne pas répéter l’effet.
3. Même numéro de version, corps différent : 409; SC-Hub doit incrémenter version.
4. Version supérieure : enregistrer une version immuable et lier supersedes_version; elle entre en revue. Tant que cette nouvelle version n’est pas approuvée, la publication précédente demeure inchangée.
5. Version inférieure ou saut de versions : rejet ou acceptation avec avertissement selon politique à définir; recommandation initiale : refuser les versions décroissantes, accepter un saut supérieur en gardant l’écart traçable.
6. URL canonique est un signal secondaire, pas la clé primaire : une URL peut changer, être réutilisée ou rediriger.
7. Empreinte normalisée est un signal de doublon : collision sur même source/URL/empreinte déclenche revue ou 409 selon cas; ne pas fusionner automatiquement deux sources distinctes.
8. Fusion de doublons inter-sources reste une décision éditoriale, avec alias/historique; ne pas perdre la provenance.

Il faut distinguer l’Idempotency-Key HTTP de la version du contenu. La première protège les répétitions réseau; la seconde protège le cycle éditorial.

## 5. Cycle d’intégration et transitions

États externes proposés : received, accepted, pending_review, published, rejected, failed, withdrawn, plus withdrawal_requested pour séparer le signal source de la décision de retrait.

    received -> accepted -> pending_review -> published
          |          |               |------> rejected
          |          |               |------> failed
          |          +------> rejected / failed
          +-----------------> rejected / failed
    published -> pending_review (nouvelle version; ancienne publication reste live)
    pending_review -> withdrawal_requested -> withdrawn (décision humaine)

**accepted** signifie seulement « payload persisté et contrôles d’intégration franchis », pas droit de publication. **pending_review** signifie disponible au réviseur Africa-Chain. **published** n’est émis qu’après publication effective Wagtail par le rôle autorisé. Une modification nouvelle repart en revue; une erreur de nouvelle version ne retire pas automatiquement l’ancienne. Un retrait externe nécessite une revue et une action explicite de retrait Wagtail.

Pour la V1, le contrat de réponse peut exposer les états et leurs codes sans présumer que toutes les transitions sont automatisées. Les rôles éditoriaux Wagtail existants gouvernent publication; le processus de revue d’import à ajouter doit s’y raccorder sans donner le groupe SC-Hub aux éditeurs.

## 6. Réponse JSON proposée

Un accusé 202 doit indiquer que la charge a été persistée, pas que l’article est accepté ou publié. Champs recommandés : schema_version, integration_id, source_id, external_id, version, state, received_at, payload_sha256, request_id, replayed et errors[]. Le JSON Schema de réponse définit la forme formelle et reste distinct d’une réponse effectivement servie par le backend.
