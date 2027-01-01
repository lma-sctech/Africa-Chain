# Qualification HTML par URL ou fichiers locaux

## Mode URL v4

Ouvrir **Sources → Qualifier → Depuis une URL** sur une fiche enregistrée. Les brouillons de l’AIE, de worldsteel et de BIMCO restent bloqués tant que les droits ne sont pas établis. L’interface et l’API vérifient la décision enregistrée. L’administrateur reste responsable de la portée du justificatif.

1. Vérifier que l’éditeur autorise la lecture automatisée de la rubrique et de l’article, le mode d’accès, la fréquence et le traitement envisagé. Enregistrer la référence et la décision uniquement si elles sont établies. Une rubrique HTML, un type, un budget d’au moins trois requêtes et un délai de 1 à 45 secondes sont requis. Si le délai autorisé dépasse 45 secondes, utiliser uniquement le mode fichiers autorisés.
2. Vérifier la sortie dans **Infrastructure**. Une sonde récente liée à cette instance du lecteur est nécessaire. Toute demande de lecture vérifie à nouveau la version, les droits et la liaison.
3. Saisir l’URL HTTPS complète de l’article sur l’hôte exact de la fiche, sans paramètres ni fragment. La liste est celle de la rubrique enregistrée. Confirmer le périmètre puis choisir **Vérifier cette URL**.
4. Le lecteur isolé reçoit des permissions à usage unique. Il lit successivement les règles robots.txt, la liste et l’article. Il exige une réponse 200 sans redirection, en UTF-8 non compressé, de 512 Kio maximum par réponse. Il vérifie les règles sur les deux chemins et la présence d’un lien vers l’article avant de le lire. Aucun script de page n’est exécuté. Une erreur interrompt la séquence sans nouvelle tentative automatique.
5. Scrapy vérifie la proposition par relecture en mémoire. L’acceptation manuelle enregistre les sélecteurs et la validation technique. Un changement de sélecteurs suspend les droits déclarés. Aucun article n’est ajouté aux Publications. Le transport des campagnes reste limité au RSS et à Atom.

Le ticket URL est consultable six minutes au maximum. Le contrôle de sortie expire au bout de cinq minutes et peut donc interrompre une lecture avant la fin du ticket. La preuve de disponibilité du lecteur et les tests hors réseau ne constituent pas un essai réel chez un éditeur.

Sur Ubuntu, `infra/ubuntu/upgrade-html-v4.sh` utilise la v3 et les fichiers `agent_v2.py`, `url_review.py`, `feed_transport.py` et `launch-feed.sh`. Les anciens conteneurs du lecteur et du relais sont arrêtés et conservés avec le suffixe `.pre-v4`. Si nécessaire hors campagne, exécuter `sudo bash /root/sc-hub-before-html-v4/upgrade-html-v4.sh rollback` puis `docker compose restart tunnel` depuis Sc-hub sur le poste. La capacité URL redeviendra indisponible.

## Périmètre au 31 décembre 2026

[Revue des six autres sources et demandes de précision](qualification-six-sources.md) · Les constats de cette revue complètent le tableau historique ci-dessous. L’OMD et Marsa Maroc disposent désormais de brouillons HTML, en plus des trois premières sources.

Neuf fiches ont été examinées dans le [catalogue réel](qualification-catalogue-reel.md) — World Steel Association, ITC, OMD, UNCTAD, BIMCO, ANP, Marsa Maroc, IEA et CSCMP. Aucune des neuf n’a reçu de validation HTML. Le contrôle hors ligne ne vérifie ni la provenance des documents ni les conditions de l’éditeur. Il ne débloque aucune sortie réseau.

## Trois premiers brouillons préparés dans Sources

[Demandes de clarification en anglais et contacts officiels](demandes-acces-html.md) · Aucun message envoyé.

Pour l’essai de 2026, la fiche worldsteel v2 vise directement l’archive annuelle. La fiche BIMCO v2 limite les articles au dossier `/news-insights/press-media/press-releases/`. Les trois chemins de détail ont passé le contrôle local de périmètre. La fiche AIE reste en v1. L’ouverture directe des conditions de l’AIE était indisponible pendant cette revue. Les extraits officiels indexés ont servi à identifier le formulaire et les points à clarifier.

Le français a été conservé et l’anglais ajouté sur les trois fiches. La qualification est en attente, sans sélecteurs enregistrés. Les documents bruts manquent. Les limites de collecte automatique et les droits applicables à ce mode d’accès restent à confirmer pour les trois éditeurs.

| Rubrique | Type | Conditions à vérifier avant import |
|---|---|---|
| [AIE](https://www.iea.org/news/) | Actualités | Les [conditions de l’AIE](https://www.iea.org/terms) prévoient une licence CC BY 4.0 pour de nombreux textes avec des exceptions. Vérifier chaque contenu et distinguer l’accès automatisé de la licence du texte. |
| [worldsteel](https://worldsteel.org/media/press-releases/2026/) | Communiqués | La [notice de copyright](https://worldsteel.org/global/copyright/) prévoit l’attribution des citations. Elle ne précise pas le régime d’une collecte automatique récurrente. Le chemin générique redirige vers cette archive. |
| [BIMCO](https://www.bimco.org/news-insights/press-media/) | Communiqués | Les [conditions](https://www.bimco.org/web/terms-conditions/) mentionnent une restriction d’accès aux bureaux membres et une permission pour la reproduction. Confirmer le périmètre admis et la date de publication dans le détail. |

La v3 relit les deux fichiers en mémoire avec la fonction de campagne `collect`. Chaque chemin ne peut fournir qu’un document, une seule fois. La cible doit figurer dans les liens sélectionnés, même si elle n’arrive pas en tête. Le résultat doit contenir un seul article avec titre, URL, date et langue, sans extrait. Le résultat de relecture reste dans le processus de l’agent. Seuls les sélecteurs, les compteurs, la langue et la confirmation de relecture sont retournés. Aucun fichier de ces trois sources n’a été traité à ce jour.

## Revue des neuf rubriques du 31 décembre 2026

Quatre liens ont pu être suivis depuis une liste vers un article dans les pages publiques consultées via la recherche web. Les vues peuvent provenir de dates d’indexation différentes. Aucun HTML brut n’a été importé. Aucun nouveau flux RSS ou Atom compatible n’a été confirmé.

| Source et référence | Résultat documentaire | Point à vérifier |
|---|---|---|
| [worldsteel](https://worldsteel.org/media/press-releases/2026/october-2026-crude-steel-production/) | Liste et détail consultés | La liste annuelle renvoie à cet article anglais du 24 novembre 2026. La date visible inclut aussi le lieu. Vérifier un attribut datetime isolé. Employer l’archive directe /media/press-releases/2026/ pour ce communiqué. |
| [ITC](https://www.intracen.org/news-and-events/news) | Couple non vérifié | Rubrique non lisible avec l’outil de consultation. La lettre trimestrielle repérée sur marketanalysis.intracen.org dépend d’un autre hôte. Aucun couple liste et article vérifié sur le domaine enregistré. |
| [OMD](https://www.wcoomd.org/fr/media/newsroom/2026/july/origin-determination-of-remanufactured-and-recycled-goods-wco-publishes-new-study.aspx) | Liste et détail consultés | La liste /fr/media/newsroom/2026.aspx mène à cet article français du 28 juillet 2026. Les articles dépendent de /fr/media/newsroom/2026/ et non du chemin de la liste. Le contrôle de préfixe actuel les refuserait. Vérifier aussi la date ISO. |
| [CNUCED](https://unctad.org/news/global-shippings-changing-map-where-trade-connections-are-growing-and-vulnerabilities-are) | Couple non vérifié | Article maritime anglais repéré par indexation seulement. Le chemin /news/ est distinct de la rubrique thématique /topic/transport-and-trade-logistics. Aucun couple vérifiable sur cette dernière. Ne pas étendre à toutes les actualités. |
| [BIMCO](https://www.bimco.org/news-insights/press-media/press-releases/2026/1118-mepc-85/) | Liste et détail consultés | La page /news-insights/press-media/ renvoie à ce communiqué anglais daté du 18 novembre 2026 dans la liste. La date de publication sur la page de détail reste à isoler. Les dates de réunion dans le texte ne conviennent pas. |
| [ANP](https://anp.org.ma/fr/publications/communique-presse) | Couple non vérifié | La rubrique française indexée sans www ne livre pas de liste lisible lors de l’ouverture. Les indicateurs trimestriels repérés sont des PDF. Confirmer l’hôte officiel de collecte et une véritable page de détail HTML. |
| [Marsa Maroc](https://www.marsamaroc.co.ma/fr/communiques-de-presse) | Couple non vérifié | La rubrique dédiée renvoie une page de refus lors de la consultation. La vue /fr/actualites expose des filtres sans couple liste et article vérifié. Ne pas réessayer automatiquement. |
| [AIE](https://www.iea.org/news/new-podcast-episode-explores-how-the-age-of-electricity-the-hormuz-crisis-and-ai-are-affecting-energy-jobs) | Liste et détail consultés | La liste /news/ mène à cette actualité anglaise du 18 décembre 2026. Le titre et la date sont visibles sur le détail. Le chemin convient au contrôle de préfixe. Distinguer les actualités des commentaires également présents et vérifier la date ISO. |
| [CSCMP](https://cscmp.org/CSCMP/CSCMP/Footer/Press_Releases.aspx) | Couple non vérifié | L’index public fait ressortir une archive avec deux segments CSCMP. La variante à un seul segment n’a pas pu être lue. Aucun article récent daté et relié à une liste de presse actuelle confirmé. |

### Contrôle du parseur sur les dates observées

**Mise à jour HTML v2.** Le parseur commun à Django et à l’agent accepte désormais les trois dates ci-dessous. Il prend en charge les noms de mois complets en français, anglais et arabe avec année sur quatre chiffres. Le suffixe ville et pays est facultatif. Les dates courtes à année ambiguë restent refusées.

Pour l’OMD, renseigner `/fr/media/newsroom/2026.aspx` comme liste et `/fr/media/newsroom/2026/` comme dossier des articles. Le dossier facultatif doit commencer et finir par / et rester sur le même domaine. Sans dossier explicite, le chemin de la liste sert de préfixe. Les remarques du tableau décrivent le constat avant correction. La présence des balises de titre, de date et de langue dans les documents bruts reste à vérifier.

**Constat initial.** La fonction Django `hub.extraction.published` a rejeté les trois chaînes visibles sur les articles de worldsteel (`24 November 2026 Brussels, Belgium`), de l’OMD (`28 juillet 2026`) et de l’AIE (`18 December 2026`). Une date ISO dans l’attribut HTML `datetime` pourrait déjà convenir. Le rendu public ne suffit pas à le vérifier. Pour BIMCO, la date est visible dans la liste et reste à confirmer dans le détail.

Priorité technique à [la rubrique de l’AIE](https://www.iea.org/news/), dont le chemin de liste correspond aux articles. Pour [l’OMD](https://www.wcoomd.org/fr/media/newsroom/2026.aspx), distinguer le chemin de la liste du préfixe des articles avant tout essai. Maintenir la vérification du domaine, des droits et des limites de fréquence. Aucun de ces constats ne vaut validation Scrapy ou autorisation de collecte.

## Parcours administrateur avec fichiers locaux

1. Ouvrir **Sources → fiche → Qualifier**. Vérifier la rubrique, la langue et les restrictions de la fiche. Conserver les droits en attente en l’absence de preuve. Choisir un seul type de publication, au moins deux pages, sans extrait.
2. Enregistrer une seule rubrique HTML avec son chemin, sans pagination. Les sélecteurs peuvent rester vides. Rouvrir **Qualifier**.
3. Dans **Qualification HTML sur Ubuntu**, sélectionner la liste et un article réellement lié depuis celle-ci. Utiliser des documents autorisés en UTF-8, au plus 60 000 caractères chacun. Retirer identifiants, jetons, données personnelles et scripts. Garder la structure, les classes, les liens, la langue du document, le titre et la date.
4. Indiquer le chemin de l’article sous la rubrique, confirmer puis cliquer sur **Analyser avec Scrapy**. Aucune récupération automatique de la page. Si la liaison est interrompue ou la fiche modifiée, relancer après vérification.
5. Vérifier les trois sélecteurs dans les documents originaux. Un lien de navigation peut ressembler à un article. Écarter une proposition ambiguë. L’acceptation enregistre la validation technique de cette version. Une modification des sélecteurs remet les droits accordés en attente.

## Traitement

Django place les fichiers dans la mémoire partagée du conteneur API. Le retrait par l’agent les supprime de cet emplacement. Un minuteur prévoit leur suppression au bout de 20 secondes si le processus reste actif. Le ticket est valable 180 secondes à compter de sa création. Le bilan temporaire ne contient pas le HTML. Une nouvelle analyse remplace la proposition précédente.

L’agent sans réseau utilise Scrapy et le validateur partagé. Il exige un titre unique, une date exploitable, une langue configurée et des liens internes à la rubrique incluant l’article. Pour départager plusieurs sélecteurs de liens, Qwen reçoit des nombres de liens uniques et de doublons pour huit candidats au maximum. Une proposition unique ne sollicite pas le modèle.

Les campagnes restent limitées aux flux RSS et Atom. Une campagne manuelle accepte de 1 à 10 sources admissibles. Le pilote prioritaire en exige trois. Un test sur deux documents ne suffit pas à certifier une rubrique entière.

## Exploitation

- Tests isolés depuis Sc-hub avec `infra/build-v2.ps1` et `docker compose -f compose.atlas.yaml run --build --rm tests`. Arrêter la pile de test avec `docker compose -f compose.atlas.yaml down`.
- Sur Ubuntu, `infra/ubuntu/install-html.sh` attend à côté de lui le lanceur de référence `launch-feed.sh`, `agent_v2.py` et `html_review.py`. Installation unique depuis l’image existante `sc-hub-runner:feed-transport`, sans téléchargement. L’image créée est `sc-hub-runner:html-v1`.
- La mise à niveau `infra/ubuntu/upgrade-html-v2.sh` attend le lanceur de référence, `extraction.py`, `catalogue.py` et `html_review.py` dans son dossier. Elle vérifie les dates et le chemin OMD sans réseau avant de basculer sur `sc-hub-runner:html-v2`. Pour revenir à la v1 hors campagne, exécuter `sudo install -m 0755 /root/sc-hub-before-html-v2 /usr/local/sbin/sc-hub-agent` puis `docker compose restart tunnel` sur le poste. Le parseur v1 ne prend pas en charge les nouveaux formats.
- La mise à niveau `infra/ubuntu/upgrade-html-v3.sh` part de la v2 avec les mêmes noms de fichiers. Elle sauvegarde le lanceur v2 dans `/root/sc-hub-before-html-v3`. Un retour à la v2 exige aussi de restaurer l’API compatible. La nouvelle API refuse un résultat dépourvu de confirmation de relecture.
- Pour revenir au lanceur initial sans HTML hors campagne, exécuter sur Ubuntu `sudo install -m 0755 /root/sc-hub-before-html-v1 /usr/local/sbin/sc-hub-agent` puis depuis Sc-hub sur le poste `docker compose restart tunnel`. L’ancien agent ne prend pas en charge les analyses HTML.
- Vérifier les vues réelles sans envoi de documents avec `docker compose run --rm --no-deps tools python tests/workspace.py`.
