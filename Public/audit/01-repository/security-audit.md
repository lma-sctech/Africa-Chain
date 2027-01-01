# Contrôles applicatifs

Revue défensive du 29 décembre 2026, limitée au code et aux déclarations. Aucun test d’intrusion. Les références renvoient au [registre](../04-risks-and-recommendations/critical-findings.md).

| Surface | Observation vérifiée | Limite ou risque |
|---|---|---|
| Configuration | backend/config/settings.py:11–21 exige la clé hors debug et lit les hôtes autorisés. Compose cible dev avec debug par défaut | Aucune valeur déployée observée. SEC-01 |
| Sessions et origines | settings.py:56–67 et 165–175, middleware CSRF, origines de confiance, cookies HttpOnly, SameSite Lax et Secure par défaut hors debug. csrf_protect sur les vues sensibles dans accounts/api_views.py | Pas de middleware CORS dédié repéré. La présence du relais de même origine ne prouve pas les règles du proxy réel |
| Accès | apps/accounts/permissions.py exclut personnel et superutilisateurs des demandes de membres. La soumission vérifie l’adresse courante. apps/directory/api_views.py:170–185 limite l’historique à la session | Aucun contrôle de droits effectifs en base ni MFA vérifié |
| Débit | settings.py:146–153 fixe des plafonds par portée, dont 10/h pour la session. frontend/lib/backend-proxy.ts:8–26 transmet une sélection d’en-têtes | La distinction des clients derrière le relais reste à tester (SEC-02) |
| Entrées, SQL et sorties | Les vues examinées construisent des requêtes ORM et utilisent les sérialiseurs DRF. Recherche ciblée de .raw( et .execute( dans le backend, seule lecture directe relevée dans core/tests.py. Aucun dangerouslySetInnerHTML repéré dans les composants | Les bibliothèques, modèles Wagtail et contenus réels n’ont pas été testés contre SQLi ou XSS |
| Appels sortants et fichiers | Base API configurée, chemins de compte énumérés, redirections amont manuelles, validation HTTP des renditions dans lib/wagtail.ts. Les liens de preuve sont des champs du sérialiseur | Aucun téléchargement serveur de ces justificatifs identifié dans ce flux. Validation effective des fichiers Wagtail et règles réseau sortantes inconnues |
| Données de diagnostic | frontend/lib/sentry.ts limite cookies, corps et paramètres. layout.tsx demande no-referrer. Le chemin d’aperçu transporte un jeton dans l’URL | Conservation des requêtes dans les journaux réels inconnue (SEC-03) |

Les recherches ont porté sur les mécanismes. Aucun contenu de configuration privée, journal brut ou donnée métier n’a été intégré aux preuves. Cette revue ne constitue pas une détection exhaustive de secrets ou de vulnérabilités.
