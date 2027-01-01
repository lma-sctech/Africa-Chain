# SC-Hub · Contrôle des 18 sources du catalogue

31 décembre 2026 · [Portail privé](http://127.0.0.1:3170/) · [Qualification technique](qualification-pilote.md) · [Transport](transport-ubuntu.md)

**0 source admissible sur 18. Le pilote exige trois sources distinctes.** Les 18 dossiers documentaires ont été mis à jour en base, sans validation humaine présumée. Les observations sont consultables dans **Sources → Dossier → Références**. Aucun changement de droits, aucune inscription et aucun envoi de message.

[Revue HTML des neuf rubriques et test des dates réelles](qualification-html.md)

[Résultats détaillés pour les six autres sources et demandes de précision](qualification-six-sources.md)

## Deux contrôles sur le portail courant

| Heure UTC | Sonde indépendante via Ubuntu | Résultat de la prévisualisation du catalogue |
|---|---|---|
| 05 h 00 min 22 s | Échec, cause non établie | 18 blocages réseau en plus des blocages des fiches |
| 05 h 01 min 05 s | Succès, même configuration | 18 sans autorisation et sans validation technique, dont 17 sans rubrique de flux configurée |

Le [contrôle Chromium](tests/catalogue_live.py) a vérifié chaque dossier et le retour du bouton **Vérifier le pilote prioritaire**. La sonde est valable au plus cinq minutes. Ce contrôle ne teste pas l’accès à chaque éditeur.

Les constats éditoriaux viennent de pages publiques et de résultats officiels indexés consultés via la recherche web. Cette session n’a adressé aucune requête du collecteur aux éditeurs. Les données Ubuntu antérieures sont signalées comme telles. La seule fiche configurée est celle de l’OMC. Son XML antérieur n’a pas été conservé. Les neuf publications existantes ne permettent pas de reconstituer cette preuve.

## Décisions pour le pilote RSS et Atom

- **À qualifier · 1** — OMC. Conserver le périmètre français, le crédit « nouvelles de l’OMC » et l’absence d’extrait. Vérifier le chemin des articles avant la prochaine lecture.
- **Non testées techniquement · 9** — worldsteel, ITC, OMD, CNUCED maritime, BIMCO, ANP, Marsa Maroc, AIE et CSCMP. Les références publiques ne suffisent pas à établir un flux compatible. L’absence de flux trouvé ne prouve pas son inexistence.
- **Incompatibles avec le pilote actuel · 8** — SteelOrbis, Fastmarkets, OMI, Tanger Med, IRENA, Supply Chain Digital, Logistics Management et TRAINS. Les causes sont propres à chaque canal, sans exclusion définitive de l’éditeur.

| ID | Éditeur et page de référence | Canal ou obstacle | Constat |
|---|---|---|---|
| 2 | [World Steel Association](https://worldsteel.org/media/press-releases/) | HTML · à confirmer | Communiqués 2026 accessibles en anglais, dont la production d’acier de novembre. Citation avec crédit prévue. Aucun flux éditorial officiel ni quota de collecte identifié. [Référence](https://worldsteel.org/global/copyright/) |
| 3 | [SteelOrbis](https://www.steelorbis.com/steel-news/post-our-news/) | Robot exclu | Le module RSS proposé sert à afficher les titres sur un site tiers. Le contrat limite les outils automatisés. Aucun droit d’import autonome dans SC-Hub établi. [Référence](https://www.steelorbis.com/support/membership-contract.htm) |
| 4 | [Fastmarkets](https://help.fastmarkets.com/en_US/apis_sub/fastmarkets-news-api) | API sous licence | L’API éditoriale existe. Jeton et habilitations nécessaires. Le site exclut les robots et l’extraction. Aucun abonnement utilisé. [Référence](https://www.fastmarkets.com/terms-of-use/) |
| 5 | [Organisation mondiale du commerce (OMC)](https://www.wto.org/french/news_f/news_f.htm) | RSS · candidat | Le répertoire RSS officiel confirme l’usage en lecteur avec attribution. Neuf notices issues de la précédente lecture HTTPS. XML non conservé et chemin annuel à revalider. Pas de nouvelle lecture individuelle. [Référence](https://www.wto.org/french/res_f/webcas_f/rss_f.htm) |
| 6 | [Centre du commerce international (ITC)](https://tradebriefs.intracen.org/2026/9/spotlight) | Canal à confirmer | Publication spécialisée repérée sur un sous-domaine distinct. L’index de presse principal n’a pas pu être vérifié. Aucun flux de presse réutilisable confirmé. [Référence](https://users.intracen.org/terms-of-use) |
| 7 | [Organisation mondiale des douanes (OMD)](https://www.wcoomd.org/fr/media/newsroom.aspx) | HTML · à confirmer | Rubrique française repérée. L’exception prévue pour certaines citations ne suffit pas à confirmer l’import systématique des communiqués. Aucun flux compatible identifié. [Référence](https://www.wcoomd.org/en/copyright.aspx) |
| 8 | [Organisation maritime internationale (OMI)](https://www.imo.org/en/about/pages/rss.aspx) | RSS · lien en erreur | Le lien anglais RSS for IMO Press Briefings du répertoire officiel aboutit à une page introuvable. Le précédent contrôle des règles depuis Ubuntu a reçu une redirection. Conserver hors du pilote jusqu’à obtention d’un lien direct exploitable. [Lien testé](https://www.imo.org/en/pages/pressbriefingsrss.aspx) |
| 9 | [ONU commerce et développement (CNUCED)](https://unctad.org/press-material/global-maritime-trade-set-to-stall-in-2026-amid-shipping-disruptions-and-trade-uncertainty) | Canal à confirmer | Communiqué maritime de 2026 repéré dans l’index officiel. L’abonnement par courriel ne fournit pas de flux XML vérifié. L’accès direct à la rubrique du catalogue reste à confirmer. [Référence](https://unctad.org/subscribe) |
| 10 | [BIMCO](https://www.bimco.org/products/data-exchange-api/) | HTML · API hors presse | Les interfaces documentées concernent SmartCon, SHIP PI et le calendrier des jours fériés. Leur accès est conditionnel. Aucune API de communiqués identifiée. [Référence](https://www.bimco.org/web/terms-conditions/) |
| 11 | [Agence nationale des ports (ANP)](https://anp.org.ma/fr/publications/communique-presse) | Hôte à confirmer | Des communiqués et indicateurs 2026 sont indexés sur anp.org.ma sans www. L’hôte enregistré diffère. Aucun changement d’origine ni flux de presse confirmé. [Référence](https://anp.org.ma/fr/services/statistiques-national) |
| 12 | [Groupe Tanger Med](https://www.tangermed.ma/fr/category/communiques-presse/) | Extraction exclue | Rubrique française de communiqués identifiée. La clause de propriété intellectuelle interdit la reprise du contenu et l’extraction même partielle des bases. Écarter ce canal sans dérogation. [Référence](https://www.tangermed.ma/fr/conditions-utilisation/) |
| 13 | [Marsa Maroc](https://www.marsamaroc.co.ma/fr/actualites) | HTML · accord à vérifier | Rubrique de presse identifiée en français. Accord écrit préalable prévu pour la reproduction même partielle. Vérifier la portée d’un usage limité aux titres et liens avant intégration. [Référence](https://www.marsamaroc.co.ma/en/terms-use) |
| 14 | [Agence internationale de l’énergie (AIE)](https://www.iea.org/documentation) | HTML · API hors presse | L’API Releases distribue des fichiers. Les actualités en anglais sont visibles sur le site. La licence ouverte de nombreux textes comporte des exceptions, notamment les données autonomes et les contenus de tiers. Flux éditorial à confirmer. [Référence](https://www.iea.org/terms) |
| 15 | [Agence internationale pour les énergies renouvelables (IRENA)](https://www.irena.org/rssfeed) | RSS · refus antérieur | Le répertoire indexé annonce Latest News. Le précédent contrôle des règles par Ubuntu a reçu HTTP 403. Aucun nouvel essai du collecteur ni changement d’identité. [Référence](https://www.irena.org/terms-and-conditions) |
| 16 | [Supply Chain Digital](https://supplychaindigital.com/news) | Robot exclu | Le contrat, section No text or data mining, or web scraping, exclut notamment la surveillance automatisée. Aucun accord spécifique identifié pour SC-Hub. Ne pas activer le collecteur. [Référence](https://supplychaindigital.com/user-agreement) |
| 17 | [Logistics Management](https://www.logisticsmgmt.com/site/follow_us) | RSS · domaine tiers | Le guide indexé désigne feeds.feedburner.com/logisticsmgmt/latest. Cette adresse sort du domaine autorisé. Aucun changement de domaine effectué. [Référence](https://www.logisticsmgmt.com/site/reprints) |
| 18 | [Council of Supply Chain Management Professionals (CSCMP)](https://cscmp.org/CSCMP/Footer/Press_Releases.aspx) | Archives · à confirmer | Archives de communiqués repérées par indexation sans www. Le lien antérieur avec www n’a pas pu être confirmé. Couverture actuelle et syndication à vérifier. [Référence](https://cscmp.org/CSCMP/CSCMP/Join/Professional_Membership.aspx) |
| 19 | [CNUCED · TRAINS](https://trainsonline.unctad.org/) | Hors périmètre | La notice indexée autorise certains usages avec crédit et limite la rediffusion. Il s’agit de données commerciales et réglementaires, hors périmètre des actualités et communiqués. Réserver à une étude de données distincte. [Référence](https://trainsonline.unctad.org/disclaimer) |

## Conditions pour avancer

1. Identifier deux autres flux éditoriaux HTTPS directs sur le domaine des fiches. Examiner en priorité les options de syndication de l’AIE et de worldsteel, sans présumer qu’elles existent. L’API de fichiers de l’AIE n’est pas un fil d’actualités.
2. Pour chaque fiche, documenter la permission, les langues, les champs et la cadence. Les dix pages du pilote sont un plafond interne. Un flux consomme une lecture XML et ne déclenche pas l’ouverture des articles.
3. Après enregistrement des paramètres et des droits, vérifier un fichier RSS ou Atom autorisé correspondant exactement à la version de la fiche. Sur les 18 sources, 12 premières rubriques documentaires sont en anglais et 6 en français, alors que les réglages de collecte initiaux sont uniformément en français. Ces langues de rubrique ne garantissent pas celles du flux.
4. Refaire la sonde puis la prévisualisation. Lancer uniquement si les trois sources sont admissibles. Aucune campagne, aucune tâche, aucune programmation créées pendant la revue.
