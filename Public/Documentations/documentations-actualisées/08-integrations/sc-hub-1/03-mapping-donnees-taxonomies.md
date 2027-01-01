# 03 — Mapping des données et taxonomies

**Statut : état actuel vérifié et correspondance cible proposée.** Le dépôt ne contient pas de modèles SC-Hub, données d’import, liens externes ni endpoint d’import. Les correspondances ci-dessous ne doivent donc pas être utilisées comme si une migration ou un flux existait.

## 1. Modèle recommandé

Ne pas transformer chaque réponse SC-Hub en NewsPage publiée. Introduire une boîte de réception transactionnelle dans une future application d’intégration, distincte du CMS:

- **IntegrationSource** : source logique enregistrée côté Africa-Chain, active ou suspendue, scopes et références de configuration; aucun secret en clair dans cette table.
- **InboundArticle** : identité stable (source_id, external_id), état courant, empreinte/version courante, référence éventuelle vers la page éditoriale créée. Contrainte unique sur (source_id, external_id).
- **InboundArticleVersion** : snapshot immuable et normalisé reçu pour chaque numéro de version; contrainte unique (inbound_article, version); stocker statut de revue, horodatage, hash et éventuelle erreur codée.
- **InboundDocument** : métadonnées + clé de stockage interne d’un fichier uploadé en quarantaine, checksum, type détecté, état antivirus et rétention. Ne pas conserver URL de fichier comme s’il avait été validé.

Ce découpage est une proposition, pas des modèles présents. Pour une première tranche, Source + Article + Version peuvent être ramenés à deux modèles si la version et les contraintes idempotentes restent explicites. Ne pas recopier les jobs de collecte, étapes navigateur, prompts complets, cookies, réponses HTTP brutes ni captures de SC-Hub. Garder son job_id comme référence externe seulement.

Après examen, un réviseur crée un brouillon NewsPage prérempli. Le brouillon conserve l’ID du système d’import via une relation depuis l’enregistrement InboundArticle, sans ajouter par défaut des champs d’exploitation externes à toutes les pages CMS. L’auteur humain contrôle puis soumet le workflow Wagtail. Les mises à jour d’un contenu déjà publié créent une nouvelle révision et n’altèrent pas la version live avant approbation.

## 2. Correspondance champ par champ

| SC-Hub-1 | Contrat proposé | Modèle actuel | Traitement cible / écart |
| --- | --- | --- | --- |
| Identifiant stable article | source.id + external_id | Aucun | Stocker et contraindre dans InboundArticle; ne pas se servir du slug Wagtail comme ID distant. |
| Identifiant du job de collecte | collection.job_id | Aucun | Garder comme référence opérationnelle compacte sur la version d’import; pas de tables/jobs SC-Hub dupliqués. |
| Source ID / nom | source.id / source.name | NewsPage.source_name (seulement nom); source.url vers source_url | Conserver l’identité complète et la provenance dans la boîte de réception; reporter nom et URL dans le brouillon éditorial. |
| URL originale / canonique | source.url / canonical_url | NewsPage.source_url | source_url peut recevoir une URL de référence approuvée. Pas de champ canonique ni d’alias présent; éviter d’écraser l’URL originale lors d’une redirection. |
| Titre | content.title | Page.title | Correspondance directe lors de la création du brouillon; titre final éditable. |
| Sous-titre | content.subtitle | Aucun | Peut contribuer à intro seulement après décision éditoriale; ne pas concaténer silencieusement ni perdre une valeur distincte en staging. |
| Texte intégral | content.body | NewsPage.body | Correspondance possible après vérification des droits, de la langue et du nettoyage. Texte brut uniquement; Wagtail body est requis. |
| Résumé | content.summary | NewsPage.intro | Correspondance naturelle à intro, mais source vs résumé LLM doit rester étiqueté en staging et relu. |
| Auteur | content.author | Aucun | Staging seulement; ne pas inventer un auteur Wagtail ou lui donner un compte CMS. |
| Organisme éditeur | content.publisher | Aucun | Staging/provenance. NewsPage.source_name décrit la source éditoriale, sans séparer auteur et éditeur. |
| Rubrique d’origine | content.section | Aucun | Staging seulement; différente de la rubrique Africa-Chain (NewsPage parent StandardPage). |
| Langue | content.language | Locale Wagtail | Staging accepte langue source; création Wagtail seulement pour locale configurée ou après traduction/politique validée. |
| Date de publication source | content.published_at | NewsPage.issue_date (DateField) | Troncature éventuelle au jour à décider et à tracer; l’API Page first_published_at désigne la publication Africa-Chain, pas la date source. |
| Dernière modification source | content.modified_at | Aucun | ImportVersion seulement; ne pas confondre avec updated_at de la page ou de Wagtail. |
| Date de collecte | collection.collected_at | Organization.collected_at, annuaire seulement | Ne pas réutiliser le champ de l’annuaire dans CMS. Stocker dans ImportVersion. |
| Type de contenu | content.content_type | Wagtail Page type / ResourcePage.resource_type | Utiliser une table de mapping contrôlée; première version cible NewsPage. Une valeur source « réglementation » ne choisit pas automatiquement RegulationPage. |
| Catégories source / suggestions | categories[] | Taxon par relations M2M | Staging conserve libellé source, code/slug proposé, origine et confiance. Un humain mappe au taxon existant; seule classification confirmée rejoint Page. |
| Mots-clés | keywords[] | Aucun champ CMS générique | Suggestions de staging; pas de champ NewsPage ou tag automatique actuellement. Un besoin de mots-clés éditoriaux doit être décidé. |
| Documents joints | documents[] | Pas de FK Document dans ces pages | Upload vers quarantaine, vérification puis relation future contrôlée; ne pas confondre avec NewsPage.cover_image ou ResourcePage.resource_url. |
| Métadonnées complémentaires | metadata | Aucun | Liste allowlistée et versionnée en staging; refuser blobs libres non bornés ou données personnelles inutiles. |
| Empreinte/version | content_sha256, version | Aucun | Enregistrer en version d’import avec contraintes d’idempotence. Wagtail revisions seules ne remplacent pas le numéro distant ni son hash. |
| Scores/qualité/confiance LLM | extraction | Aucun | Staging comme information advisory et provenance; pas dans une API publique ni comme validation de publication. |
| Enrichissement Africa-Chain | Absent du payload | intro final, taxons vérifiés, auteur/révision Wagtail | Source de vérité Africa-Chain; champs en écriture protégée contre l’overposting du client. |

## 3. Taxonomies: couverture et règles de mapping

Les types initiaux sont theme, sector, mode, country, region, route, actor_type et persona. Les pages CMS utilisent des liens taxonomiques contrôlés par type : NewsPage/RegulationPage/ResourcePage/EventPage ont themes, sectors, modes, countries, audiences; GlossaryPage a seulement themes. Ni region ni route ne sont actuellement liés par champ aux pages. L’annuaire utilise country et taxons sur Organization.

| Domaine demandé | Mapping candidat, à valider | Règle prudente |
| --- | --- | --- |
| Transport, logistique | sector + theme; mode si une modalité transport précise; route seulement si le code existant de taxon route représente réellement un corridor | Une catégorie LLM ne devient jamais taxon sans correspondance exacte et revue. |
| Supply Chain | theme / sector | Définir termes contrôlés d’abord; ne pas supposer une catégorie ou un terme « supply chain » déjà existant. |
| Douane, commerce international | theme / sector / country; éventuellement region | Ne pas créer de type douane dédié sans preuve d’un besoin; valider les termes. |
| Réglementation | type de page RegulationPage si l’éditeur le confirme; taxons theme/sector/country | Le texte d’un article de réglementation n’équivaut pas automatiquement à une fiche réglementaire. |
| Industrie | sector / theme | Vocabulaire et termes disponibles à inventorier avec le responsable de taxonomie. |
| Technologies, innovation | theme / sector | Ne pas créer une taxonomie technologie séparée si un thème suffit. |
| Formation, emploi | persona / theme / sector | Aucun modèle d’offre d’emploi/formation identifié; ne pas détourner EventPage ou ResourcePage. |
| Marchés publics | theme / country | Pas d’objet appel d’offres actuel; hors mapping automatique V1. |
| Institutions, organismes | actor_type / sector / country pour Organization | actor_type est une classification annuaire; ce n’est ni auteur d’article ni organisme éditeur. |

Le mapping à construire doit résoudre un couple contrôlé (kind.code, slug/code), vérifier actif et locale de libellé, et envoyer les propositions inconnues dans la revue sans créer Taxon automatiquement. La migration des catégories legacy a aliasé type-acteur vers actor_type; l’API annuaire renvoie encore un alias historique pour compatibilité dans sa réponse taxonomies, alors que l’API taxonomy emploie le code canonique.

## 4. Classement par coût de changement

| Niveau | Éléments |
| --- | --- |
| Réutilisable immédiatement | Wagtail NewsPage comme cible éditoriale finale; Page.title/slug, intro, body, source_name, source_url, issue_date, cover_image et taxons après revue. Endpoints taxonomy en lecture pour obtenir les valeurs actuelles. |
| Adaptation backend indispensable | Nouvelle application et modèles de réception/version; API machine; validation schema/provenance; identité de source; contraintes d’unicité/idempotence; compte machine/scopes; revue contrôlée; tests et OpenAPI. |
| Évolution Wagtail | Seulement le lien d’import vers l’article ou une interface de création de brouillon après revue; publication exclusivement par workflow existant. Éviter une refonte des modèles CMS tant qu’un champ éditorial manquant n’est pas démontré. |
| Migration DB probable | Table(s) source, article/version, document et/ou lien page; index/contraintes uniques. Toute migration à concevoir, vérifier sur données et autoriser avant application. Rien n’a été créé dans cette mission. |
| À conserver dans SC-Hub-1 | Configurations de collecte, navigation navigateur, historique détaillé des jobs/requêtes, caches/réponses/fichiers originaux, prompts détaillés, politiques de retry du collecteur. Africa-Chain ne garde que références/hashes/métadonnées nécessaires. |
| À décider/autoriser | Texte intégral, réutilisation/publication, licences, conservation, pays d’hébergement, fichiers, traduction, exactitude de provenance et durées de purge. |

## 5. Champs à ne pas confondre

- issue_date = date de publication déclarée par la source; first_published_at = première publication Africa-Chain.
- collected_at = instant de collecte SC-Hub; updated_at = mise à jour de la ligne Organization ou Taxon; aucun de ces champs n’est un timestamp générique de page importée.
- source_name/source_url décrivent la provenance éditoriale sur NewsPage, pas l’identité d’un connecteur authentifié ni un ID source.
- taxon proposé par LLM ≠ taxon validé; qualité/confidence ≠ décision de publier.
- URL d’un document ≠ fichier contrôlé; URL fournie à l’intégration ne doit pas être récupérée automatiquement par le serveur.
