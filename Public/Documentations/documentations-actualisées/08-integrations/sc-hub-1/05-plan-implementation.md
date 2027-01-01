# 05 — Plan d’implémentation proposé

**Statut : plan non approuvé, aucune fonctionnalité d’intégration développée.** Les priorités ordonnent le travail; P1 n’autorise pas à lui seul la transmission de contenu soumis à des droits non confirmés.

## Jalons et dépendances

| Priorité | Lot | Travail | Critères de sortie |
| --- | --- | --- | --- |
| **P1 — Bloquant** | Décisions produit/sécurité/juridique | Confirmer SC-Hub serveur vs local, sources autorisées, texte intégral/extraits, pays/langues, propriétaires de revue, rétention et limites. | Décisions écrites; aucun champ ou flux contentieux activé sans preuve. |
| **P1 — Contrat** | V1 du contrat API | Valider article-import.schema, response schema, routes, codes d’erreur, Idempotency-Key, identité de source, politique de version et statut. Versionner la spécification OpenAPI. | SC-Hub et Africa-Chain emploient le même exemple contractuel; tests de compatibilité/JSON Schema passent. |
| **P1 — Fondation backend** | Boîte de réception | Nouvelle application Django, source autorisée, enregistrement/version immutable, hash et contraintes uniques; migration réversible et testée. Stocker uniquement données nécessaires. | Aucune page Wagtail publiée par POST; doublon concurrent ne crée pas deux versions; rétention définie. |
| **P1 — API machine** | Authentification et endpoint d’ingestion | Authentificateur service dédié, scopes source, validation stricte, limite de débit/taille, idempotence transactionnelle, status polling et OpenAPI. | Tests positifs/négatifs complets, erreurs sans fuite, aucun changement de permission membre existante. |
| **P1 — Revue** | Interface opérateur sans nouvelle UI publique | Examiner l’import dans Django Admin ou interface CMS restreinte; état de preuve/licence, source, hash, langue, suggestions et décision de rejet/acceptation. Action de création d’un brouillon Wagtail séparée. | Aucun import n’est live; chaque création de brouillon garde provenance et auteur/revision traçables; workflow actuel exigé pour publication. |
| **P1 — Client SC-Hub** | Adaptateur serveur | Depuis le composant confidentiel SC-Hub, calculer payload conforme, signer, envoyer, garder request_id, traiter 202/409/429/5xx et réinterroger status. | Secret hors client local et navigateur; tests de retry n’engendrent aucun doublon. |
| **P2 — Documents** | Upload/quarantaine et liens | Endpoint upload binaire, contrôle hash/MIME/antivirus, storage privé, lien vers import, purge. | Fichier non consultable/public avant décision; tests de malware simulé, faux MIME, dépassement et purge. |
| **P2 — Mises à jour/retraits** | Révision et source events | Nouvelles versions, URL modifiée, articles publiés déjà connus, retrait à la source, demande de retrait à valider par éditeur. | L’ancienne version live persiste jusqu’à approbation; état source ne dépublie jamais automatiquement. |
| **P2 — Exploitation** | Observabilité et runbook | Dashboards/alertes, quotas, clés rotation, suspendre une source, reprise, incidents et purge. | Procédures vérifiées en environnement de test; acteur et owner identifiés. |
| **P3 — Volume / intégrations étendues** | Optimisation conditionnelle | Outbox/Celery, notifications de statut, multiples sources, lots volumineux, mapping plus riche, indicateurs qualité. | Justifiés par volume et mesure; aucune publication automatique; rétrocompatibilité API. |

## Ordre technique conseillé

1. Définir le modèle de menace et la topologie SC-Hub confidentielle.
2. Faire approuver droits et données avant de bâtir le stockage du corps intégral.
3. Geler contrat et erreurs, générer schéma, ajouter fixtures contractuelles partagées.
4. Construire et tester la boîte de réception seule, sans route d’écriture Wagtail.
5. Ajouter identité service, validation, idempotence, audit et endpoint status.
6. Construire interface de revue puis action explicite « créer un brouillon ».
7. Brancher l’adaptateur SC-Hub en environnement isolé et surveiller les doublons/erreurs.
8. Tester version corrigée, rejet, indisponibilité, rollback, rotation/rejeu et absence de publication.
9. Ouvrir uniquement une source autorisée, avec quota faible, procédure pause et audit.
10. Étendre aux documents et événements source seulement après validation de la politique de fichiers/retrait.

## Tests d’acceptation obligatoires

- Requête anonyme, compte membre, rédacteur, éditeur CMS et source SC-Hub: seuls scopes attendus; aucun accès croisé entre sources.
- Signature fausse/expirée, replay nonce, clé révoquée, timestamp hors fenêtre et rotation.
- Schéma incomplet, champs inconnus, Unicode, dates avec/sans timezone, URL, texte/fichier au-dessus des limites.
- Même identifiant/numéro/hash répété, même numéro avec autre hash, version décroissante, course simultanée et reprise après timeout.
- Article reçu, accepté, rejeté, réessayé, soumis en revue et créé en brouillon; API publique n’expose ni import ni draft.
- Une publication requiert le workflow Wagtail existant et un éditeur-publicateur distinct de l’auteur.
- Mise à jour n’écrase pas le live avant revue; source withdrawal n’entraîne pas de retrait automatique.
- Logs/audit expurgés, documents privés, quotas, rétention/purge et reprise testés.
- OpenAPI, JSON Schema client, migrations et tests attribuables à un même commit/CI; déploiement exige approbation séparée.

## Hors périmètre de la V1 de la passerelle

Ne pas intégrer les jobs de navigation, les cookies, historique d’exploration, prompts ou tokens Ollama, collecte autonome par Africa-Chain, publication automatique, nouvel index moteur, analytics de confiance visible, vecteurs, ou connexion SQL. Ne pas refondre frontend/public API si l’administration de revue suffit.

## Portes de validation

- **Porte A — droit et sécurité** : autorisation de source, réutilisation, secret/service, environnement et limites.
- **Porte B — test d’intégration** : contrats et isolation technique validés en environnement non public.
- **Porte C — pilote restreint** : source, durée, volume et propriétaire explicitement approuvés; arrêt/purge testés.
- **Porte D — ouverture** : revue humaine des résultats et décision Go/No-Go. Aucun jalon technique ne vaut autorisation juridique ou éditoriale.
