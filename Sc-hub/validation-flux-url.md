# Vérifier un flux RSS ou Atom depuis Sources

1. Enregistrer une seule rubrique RSS ou Atom et le préfixe des articles sur le même domaine HTTPS. Sélectionner actualités ou communiqués, sans extrait.
2. Documenter les droits et terminer la revue de la fiche. Vérifier que la fréquence et le mode d’accès sont autorisés. Un délai compris entre 1 et 45 secondes est requis par le lecteur en ligne.
3. Vérifier la sonde dans Infrastructure. Dans Sources, ouvrir la fiche, vérifier l’adresse enregistrée et confirmer les deux requêtes avant de cliquer sur **Vérifier le flux par URL**.
4. Attendre le résultat. Une réussite valide la version de la fiche avec la date et le nombre de notices contrôlées, dans la limite de dix. L’ouverture d’une campagne reste une action distincte.

Ubuntu consulte uniquement `/robots.txt` puis le flux enregistré via la passerelle. Chaque lecture exige un accord ponctuel du serveur Django. Un refus, une redirection, une fiche modifiée ou une perte de la preuve réseau interrompent le contrôle. Le lecteur ne suit aucun lien d’article.

Le XML UTF-8 est analysé en mémoire sur Ubuntu, sans transmission du contenu à Django ou Qwen. Les liens, dates, langues et titres doivent respecter la fiche. Ce contrôle ne prouve ni les droits d’usage ni la couverture de dix jours. L’import local d’un XML autorisé reste disponible séparément.

## Exploitation

Le script `infra/ubuntu/upgrade-feed-url.sh` cible le lanceur period-v1 et le lecteur html-v4. Il conserve le lecteur précédent arrêté et sauvegarde le lanceur avant bascule. La passerelle et le relais restent en place.

Pour restaurer la version précédente hors campagne, exécuter sur Ubuntu `sudo bash /root/sc-hub-before-feed-url-v1/upgrade-feed-url.sh rollback` puis, depuis Sc-hub sur le poste, `docker compose restart tunnel`. Refaire le diagnostic dans Infrastructure.
