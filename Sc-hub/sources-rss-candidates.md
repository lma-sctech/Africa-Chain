# SC-Hub · Dix pistes RSS pour la veille économique et logistique

31 décembre 2026 · [Tableau CSV](sources-rss-candidates.csv) · [Catalogue actuel](qualification-catalogue-reel.md)

## Revue des droits du 31 décembre 2026

Les [dix dossiers documentaires](research-rss.json) sont disponibles dans **Sources → Veille RSS** en attente de revue. Import contrôlé dans Django, dix créations et aucune mise à jour. Les questions aux éditeurs sont enregistrées dans les dossiers. Aucun envoi.

**Ordre de vérification** — P1 pour clarifier en premier la veille interne, P2 pour préciser la licence ou le périmètre, P3 pour lever un blocage explicite ou technique. Ces priorités sont documentaires. Les dix sources restent inactives pour cette campagne.

| Source | Priorité | Usage et preuve | Contrôle des chemins |
|---|---|---|---|
| Banque des règlements internationaux | P1 | La BRI propose le flux Media releases et permet certains usages non commerciaux. Pour un extrait, vérifier notamment le plafond de 400 mots et 10 %, la citation et le lien original. Les statistiques suivent un régime distinct. [Référence](https://www.bis.org/about/terms-conditions) | Préfixe candidat /media-releases/. Communiqués. Vérifier que les anciens liens ne suivent pas un autre format. |
| SteelOnTheNet · Insights | P1 | Le flux Insights est annoncé. La reproduction ou redistribution commerciale nécessite une permission écrite. L’usage interne des métadonnées reste à préciser. [Référence](https://www.steelonthenet.com/legal.html) | Préfixe candidat /insights/. Analyses à classer séparément. Le flux général de nouvelles renvoie aussi vers des éditeurs tiers. |
| Le Matin | P2 | Le Matin publie son flux Économie. Les CGU limitent la reproduction documentaire à un usage privé et personnel, sauf accord écrit de Maroc Soir. [Référence](https://lematin.ma/conditions-generale-d-utilisation) | Préfixe candidat /economie/. Vérifier les liens de la rubrique Économie et éviter les contenus réservés. |
| Les Inspirations ÉCO | P2 | Le site réserve les droits. Seul un annuaire étaye cette adresse. Aucune licence de flux applicable au domaine principal établie. [Référence](https://leseco.ma/) | Préfixe candidat /business/. Flux général. Le chemin Business ne suffit pas si le XML contient plusieurs rubriques. |
| Médias24 | P2 | L’éditeur documente un accès payant pour certains contenus. Aucun droit d’agrégation confirmé. L’adresse RSS vient d’un annuaire. [Référence](https://medias24.com/2022/02/27/medias24-deploie-son-paywall/) | Préfixe candidat /2026/. Le chemin annuel est provisoire. Risque de rejet aux changements d’année. |
| Africanews | P2 | L’abonnement via un agrégateur est documenté. Les conditions générales limitent la copie à un usage personnel non commercial. La conservation collective reste à clarifier. [Référence](https://fr.africanews.com/page/terms/) | Préfixe candidat /2026/. Fil généraliste. Chemins annuels et filtrage thématique à traiter. |
| MarineLink | P3 | MarineLink exige un écrit préalable pour la surveillance et la collecte automatisées. La page RSS ne précise pas de dérogation pour SC-Hub. Distribution et usage commercial également encadrés. [Référence](https://www.marinelink.com/pages/terms) | Préfixe candidat /news/. Vérifier que toutes les entrées restent dans les nouvelles maritimes. |
| Supply Chain Dive | P3 | Les conditions d’Informa TechTarget liées au pied de page excluent robots et extraction de données sauf permission expresse. Adresse issue d’un annuaire. [Référence](https://www.informatechtarget.com/terms-of-use/) | Préfixe candidat /news/. Contrôler les liens hors rubrique, notamment les contenus partenaires. |
| Hespress اقتصاد | P3 | Les clauses 7 et 8 encadrent les licences de republication et le lien vers Hespress. Elles ne suffisent pas à établir les modalités du flux économique. URL issue d’un annuaire. [Référence](https://www.hespress.com/conditions) | Les chemins en arabe encodés et les articles à la racine ne passent pas les contrôles actuels. |
| Connaissance des Énergies | P3 | Le site mentionne RSS et limite la copie à un usage personnel privé hors accord écrit. Les brèves AFP ont des droits distincts. Exclure ces dépêches du pilote. [Référence](https://www.connaissancedesenergies.org/mentions-legales) | Article à la racine. Aucun sous-dossier commun confirmé. |

Le [flux de communiqués de la BRI](https://www.bis.org/rss) est la première piste. Son adresse correspond au lien officiel. Le XML brut reste non vérifié. Pour SteelOnTheNet, limiter la demande au [flux Insights](https://www.steelonthenet.com/steel-industry-feeds.php). Les [conditions de Supply Chain Dive](https://www.supplychaindive.com/) sont liées au pied de page. Le classement « Interdit » pour les deux restrictions explicites vaut en l’absence d’une dérogation adaptée.

Aucun quota vérifié pour les deux requêtes du lecteur via la passerelle. La conservation interne des titres, liens, dates, langues et sources reste à confirmer. La publication sur Africa-Chain est exclue de ce pilote. Aucun préfixe de remplacement établi pour Hespress et Connaissance des Énergies. Le filtre de chemins est conservé.

## Contrôle du 31 décembre 2026 · Campagne non lancée

Période demandée du **22 au 31 décembre 2026 inclus**, heure de Casablanca. Les dix sources sont désormais inscrites dans le groupe **Veille RSS** du [portail SC-Hub](http://127.0.0.1:3170/). Le catalogue compte 28 fiches. Aucun envoi aux éditeurs. Aucune tâche créée.

| Fiches | État de préparation | Blocage |
|---|---|---|
| 20 à 26 et 29 | Huit brouillons de flux | Droits en attente et XML non validé |
| 27 et 28 | Hespress et Connaissance des Énergies, adresses dans les notes | Mêmes blocages et absence de préfixe admissible |

La vérification de sortie indépendante a réussi. Les quatre prévisualisations de trois, trois, trois et une fiches ont donné zéro source admissible. Ce contrôle initial précédait l’élargissement de la sélection manuelle à dix sources. Aucun démarrage automatique n’est prévu.

La période a servi à contrôler les données déjà présentes. Aucune publication de ces dix sources ne figurait en base sur cet intervalle. Ce résultat ne renseigne pas sur leur activité réelle. Le [lecteur RSS](backend/hub/feeds.py) accepte désormais une période inclusive en heure du Maroc. Une couverture historique complète peut nécessiter une archive autorisée et une gestion des résultats au-delà des dix publications retenues par flux.

### Contrôle après déploiement du filtre

La prévisualisation du groupe complet dans Chromium pour les dates du 22 au 31 décembre a rendu **0 admissible sur 10**. Après vérification de la passerelle indépendante, le contrôle Django confirme les mêmes motifs de droits et de validation XML, et deux chemins à préciser. La sélection de dix sources et la période ne bloquent plus. Aucune campagne réelle ni tâche en attente, neuf publications existantes inchangées.

## Recherche initiale

Les dix hôtes étaient absents des 18 fiches initiales du portail. Quatre éditeurs sont marocains. Cinq flux sont en français, un en arabe et quatre en anglais, selon les rubriques ou annuaires consultés. La langue déclarée dans le XML reste à contrôler.

## Adresses à examiner

Les liens RSS ouvrent les adresses candidates. Les références distinguent les liens donnés par l’éditeur des adresses signalées par Feeder. Pour MarineLink et Connaissance des Énergies, l’éditeur mentionne le service RSS et l’annuaire précise l’adresse.

| Priorité | Source et langue | Couverture | Flux direct | Référence |
|---|---|---|---|---|
| Pilote proposé | Le Matin · FR | Maroc · économie, industrie et logistique | [RSS](https://lematin.ma/rssFeed/4) | [Éditeur](https://lematin.ma/rss/economie) |
| Pilote proposé | MarineLink · EN | Transport maritime, ports et construction navale | [RSS](https://www.marinelink.com/news/rss) | [Éditeur](https://www.marinelink.com/feeds) · [Feeder](https://feeder.co/discover/9dc0edf5bc/marinelink-com-news) |
| Pilote proposé | Supply Chain Dive · EN | Fret, approvisionnement et chaînes logistiques | [RSS](https://www.supplychaindive.com/feeds/news/) | [Feeder](https://feeder.co/discover/7e799b3839/supplychaindive-com-news) |
| Réserve pilote | Banque des règlements internationaux · EN | Paiements transfrontaliers et finance du commerce | [RSS](https://www.bis.org/doclist/all_pressrels.rss) | [Éditeur](https://www.bis.org/rss) |
| Périmètre fragile | Les Inspirations ÉCO · FR | Maroc · financement des PME, industrie et énergie | [RSS](https://leseco.ma/feed) | [Feeder](https://feeder.co/discover/bff0c95224/leseco-ma) |
| Périmètre fragile | Médias24 · FR | Maroc · infrastructures, investissements et entreprises | [RSS](https://medias24.com/feed/) | [Feeder](https://feeder.co/discover/993971ce34/medias24-com) |
| Périmètre fragile | Africanews · FR | Afrique · commerce continental, industrie et ports | [RSS](https://fr.africanews.com/feed/rss) | [Éditeur](https://fr.africanews.com/page/widgets/) |
| Chemin bloqué | Hespress اقتصاد · AR | Maroc · exportations, prix et commerce extérieur | [RSS](https://www.hespress.com/economie/feed) | [Feeder](https://feeder.co/hi/discover/cf16097ad4/hespress-com) |
| Chemin bloqué | Connaissance des Énergies · FR | Énergie, solaire africain et marchés de l’électricité | [RSS](https://www.connaissancedesenergies.org/rss.xml) | [Éditeur](https://www.connaissancedesenergies.org/mentions-legales) · [Feeder](https://feeder.co/ar/discover/082611d679/connaissancedesenergies-org-rss-xml) |
| Analyses | SteelOnTheNet · Insights · EN | Acier, investissements industriels et décarbonation | [RSS](https://www.steelonthenet.com/insights/steel-insights.xml) | [Éditeur](https://www.steelonthenet.com/steel-industry-feeds.php) |

## Compatibilité avec le lecteur actuel

Le contrôle local dans Docker a utilisé [Section](backend/hub/qualification.py), [feed_section et article_path](backend/hub/feeds.py). Pour chaque domaine, un exemple public indépendant du flux a servi à tester le chemin. Huit combinaisons passent ce contrôle de structure. Il ne démontre ni la présence de l’article dans le flux ni la validité du fichier XML.

| Éditeur | Exemple réel | Préfixe testé | Point de vigilance |
|---|---|---|---|
| Le Matin | [Article](https://lematin.ma/economie/avec-sa-geographie-le-maroc-doit-devenir-un-hub-logistique-integre/345165) | `/economie/` | Vérifier les liens de la rubrique Économie et éviter les contenus réservés. |
| MarineLink | [Article](https://www.marinelink.com/news/south-korea-battles-oil-spill-two-tankers-545350) | `/news/` | Vérifier que toutes les entrées restent dans les nouvelles maritimes. |
| Supply Chain Dive | [Article](https://www.supplychaindive.com/news/china-export-frontloading-fuels-transpacific-trade-matson-says/827131/) | `/news/` | Contrôler les liens hors rubrique, notamment les contenus partenaires. |
| Banque des règlements internationaux | [Article](https://www.bis.org/media-releases/20261029-cpmi-publishes-analysis-how-central-banks-support-payment-system-safety-and-efficiency-and) | `/media-releases/` | Communiqués. Vérifier que les anciens liens ne suivent pas un autre format. |
| Les Inspirations ÉCO | [Article](https://leseco.ma/business/efficacite-energetique-les-angles-morts-du-financement-des-pme.html) | `/business/` | Flux général. Le chemin Business ne suffit pas si le XML contient plusieurs rubriques. |
| Médias24 | [Article](https://medias24.com/2026/10/28/lancement-imminent-des-travaux-de-tanger-med-3-nador-west-med-bientot-operationnel-1784917/) | `/2026/` | Le chemin annuel est provisoire. Risque de rejet aux changements d’année. |
| Africanews | [Article](https://fr.africanews.com/2026/03/30/guerre-au-moyen-orient-au-maroc-le-port-de-tanger-anticipe-une-hausse-du-trafic/) | `/2026/` | Fil généraliste. Chemins annuels et filtrage thématique à traiter. |
| Hespress اقتصاد | [Article](https://www.hespress.com/%D8%A7%D9%84%D9%85%D8%BA%D8%B1%D8%A8-%D9%8A%D8%B1%D8%A7%D9%87%D9%86-%D8%B9%D9%84%D9%89-%D8%A5%D9%86%D8%B9%D8%A7%D8%B4-%D8%A7%D9%84%D8%B5%D8%A7%D8%AF%D8%B1%D8%A7%D8%AA-1834073.html) | Aucun admissible | Les chemins en arabe encodés et les articles à la racine ne passent pas les contrôles actuels. |
| Connaissance des Énergies | [Article](https://www.connaissancedesenergies.org/le-developpement-du-solaire-en-afrique-tres-sous-estime-dans-les-statistiques) | Aucun admissible | Article à la racine. Aucun sous-dossier commun confirmé. |
| SteelOnTheNet · Insights | [Article](https://www.steelonthenet.com/insights/steel-decarbonisation-heroic-bet.html) | `/insights/` | Analyses à classer séparément. Le flux général de nouvelles renvoie aussi vers des éditeurs tiers. |

## Conditions avant activation

- La consultation publique n’a pas fourni le XML brut des dix adresses. Aucune lecture des flux par Ubuntu et aucun changement de droits.
- Vérifier les conditions d’agrégation interne, l’attribution, la fréquence et le mode d’accès pour chaque éditeur. Étudier séparément toute diffusion sur Africa-Chain.
- Vérifier une réponse directe HTTPS 200 et le format RSS 2.0 avec les en-têtes acceptés par le lecteur. Contrôler la langue, les dates, les titres, les liens et les doublons dans le XML réel.
- Le lecteur examine toutes les entrées avant d’en retenir dix. Un seul lien hors domaine ou hors préfixe peut invalider l’ensemble. Les préfixes annuels sont provisoires. Ne pas assouplir le contrôle pour forcer une intégration.
- Le CSV sert à la revue. Il ne vaut pas autorisation d’import ni de collecte.
