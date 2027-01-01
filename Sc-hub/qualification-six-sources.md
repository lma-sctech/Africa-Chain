# SC-Hub · Revue des six autres sources HTML

31 décembre 2026 · [Portail privé](http://127.0.0.1:3170/) · [Parcours de qualification](qualification-html.md) · [Trois premiers dossiers](demandes-acces-html.md)

**Aucune des six sources n’est prête à lancer.** Aucun flux RSS ou Atom officiel utilisable n’a été établi pour ces rubriques. Les consultations ci-dessous proviennent du Web public ou de résultats indexés. Le lecteur Ubuntu n’a pas sollicité les éditeurs. Les permissions et quotas sont à confirmer. Une consultation publique ne valide ni la collecte automatique ni la publication sur Africa-Chain.

| Source | Observation vérifiée | Décision dans Sources |
|---|---|---|
| OMD | [Liste 2026](https://www.wcoomd.org/fr/media/newsroom/2026.aspx) et [article du 28 juillet](https://www.wcoomd.org/fr/media/newsroom/2026/july/origin-determination-of-remanufactured-and-recycled-goods-wco-publishes-new-study.aspx) lisibles en français. [Règles de reproduction](https://www.wcoomd.org/en/copyright.aspx) | Brouillon HTML en attente. Dossier des articles limité à `/fr/media/newsroom/2026/`. |
| Marsa Maroc | Lien daté du 17 février 2025 sur la [liste](https://www.marsamaroc.co.ma/fr/actualites). Détail confirmé par indexation uniquement. [Conditions](https://www.marsamaroc.co.ma/en/terms-use) | Brouillon Actualités en attente. La rubrique distincte des communiqués a renvoyé un refus. Aucun nouvel essai automatique. |
| ITC | Index de presse non vérifiable. Les lettres spécialisées relèvent d’autres hôtes. | Demander la liste de référence. |
| CNUCED | [Communiqué maritime 2026](https://unctad.org/system/files/press-material/pr26020_rmt26_en.pdf) indexé. La liaison entre la rubrique thématique et les articles reste incertaine. | Garder la rubrique maritime sans élargir à toutes les actualités. |
| ANP | Aucun texte exploitable lors de l’ouverture de la liste avec ou sans www. Indicateurs trimestriels indexés en PDF. | Confirmer le domaine et demander un canal HTML ou XML. |
| CSCMP | [Archive](https://cscmp.org/CSCMP/CSCMP/Footer/Press_Releases.aspx) consultable. Premier lien repéré en 2024 vers un PDF. | Demander un canal de presse actuel hors espace membre. |

Les chemins et dates de l’OMD et de Marsa Maroc ont été vérifiés localement avec le code Django. Aucun sélecteur ni droit n’a été prévalidé. Les quatre autres sources n’ont pas reçu de configuration de collecte.

# Demandes de précision

**Brouillons non envoyés.** Ajouter l’identité et l’organisation du demandeur avant tout envoi. Les points de contact sont des canaux d’orientation. Pour toute réponse favorable, préciser les limites et la référence de l’accord dans Sources. Les dix secondes proposées proviennent de la configuration interne de SC-Hub.

## Centre du commerce international (ITC)

Préciser l’adresse de la rédaction et le canal de presse officiel. Les conditions du compte ITC et des outils analytiques ne valent pas autorisation pour les actualités.

[Rubrique examinée](https://www.intracen.org/news-and-events/news) · [Orientation pour la demande](https://www.intracen.org/file/chartingaroadmaptoregionalintegrationlowrespdf)

**Orientation proposée** — [itcreg@intracen.org](https://www.intracen.org/file/chartingaroadmaptoregionalintegrationlowrespdf)

Hello,

Could you point us to ITC’s official news desk, its available languages and an official RSS or Atom feed? If no feed is offered, which HTML listing and linked news article should we use for a one-time check?

May we run a single internal test using SC-Hub/2.0 over Tor without intentional identity changes? For HTML we would make up to three HTTPS requests at least ten seconds apart, checking robots.txt, the list and the linked article. We would process HTML in memory, pass only link counts to a local model and retain no article text. What limits and attribution apply? Separately, may we keep title, link, date, language and source internally? We would not publish this material.

Thank you for your guidance.

---

## Organisation mondiale des douanes (OMD)

La notice de l’OMD exige une permission écrite pour la reproduction ou la modification, avec une exception limitée pour les citations et illustrations non commerciales attribuées. Faire confirmer la lecture automatique et le traitement des métadonnées.

[Rubrique examinée](https://www.wcoomd.org/fr/media/newsroom/2026.aspx) · [HTML · OMD](https://www.wcoomd.org/fr/media/newsroom/2026/july/origin-determination-of-remanufactured-and-recycled-goods-wco-publishes-new-study.aspx)

**Orientation proposée** — [Information@wcoomd.org](https://www.wcoomd.org/copyright)

Bonjour,

Pour la liste française de 2026 et l’article du 28 juillet sur les produits remanufacturés, pouvez-vous confirmer par écrit le droit de réaliser ce contrôle et l’attribution requise ?

Autorisez-vous un test interne unique par SC-Hub/2.0 via Tor sans rotation volontaire, trois requêtes HTTPS au maximum (robots.txt, liste, article), espacées d’au moins 10 s ? Traitement en mémoire, seuls des compteurs vont au modèle local. Aucun texte conservé ni publié. Quelles limites et quel crédit appliquer ? Séparément, pouvons-nous conserver titre, URL, source, date et langue en interne ?

Merci pour votre aide.

---

## ONU commerce et développement (CNUCED)

Aucun droit de collecte établi pour la rubrique maritime. Ne pas appliquer les conditions du Data Hub ou de TrainForTrade aux communiqués. Ne pas élargir la rubrique aux autres actualités.

[Rubrique examinée](https://unctad.org/topic/transport-and-trade-logistics) · [Orientation pour la demande](https://unctad.org/system/files/press-material/pr26020_rmt26_en.pdf)

**Orientation proposée** — [unctadpress@unctad.org](https://unctad.org/system/files/press-material/pr26020_rmt26_en.pdf)

Bonjour,

Quelle liste ou quel flux officiel couvre exclusivement le transport maritime, avec quelles langues et conditions d’accès ? Les liens sous /news/ ou /press-material/ sont-ils compris ?

Autorisez-vous un test interne unique par SC-Hub/2.0 via Tor sans rotation volontaire, trois requêtes HTTPS au maximum (robots.txt, liste, article), espacées d’au moins 10 s ? Traitement en mémoire, seuls des compteurs vont au modèle local. Aucun texte conservé ni publié. Quelles limites et quel crédit appliquer ? Séparément, pouvons-nous conserver titre, URL, source, date et langue en interne ?

Merci pour votre aide.

---

## Agence nationale des ports (ANP)

La liste n’a renvoyé aucun texte exploitable à l’outil de consultation sur les deux hôtes. Les indicateurs identifiés sont en PDF. Aucune licence de lecture automatique ou de restitution établie.

[Rubrique examinée](https://anp.org.ma/fr/publications/communique-presse) · [Indicateurs du premier trimestre 2026](https://anp.org.ma/fra/CommuniquesPress/INDICATEURS%20TRIMESTRIELS%20T1%202026.pdf)

**Destinataire à confirmer** — Aucun contact presse fiable identifié. Utiliser le canal institutionnel de l’ANP pour demander une orientation.

Bonjour,

Quel est l’hôte canonique de la rubrique presse, avec ou sans www ? Existe-t-il un flux ou une paire liste et article HTML en français ou en arabe, distincte des PDF financiers ?

Autorisez-vous un test interne unique par SC-Hub/2.0 via Tor sans rotation volontaire, trois requêtes HTTPS au maximum (robots.txt, liste, article), espacées d’au moins 10 s ? Traitement en mémoire, seuls des compteurs vont au modèle local. Aucun texte conservé ni publié. Quelles limites et quel crédit appliquer ? Séparément, pouvons-nous conserver titre, URL, source, date et langue en interne ?

Merci pour votre aide.

---

## Marsa Maroc

Les conditions exigent un accord écrit préalable pour reproduire tout ou partie des éléments du site. Demander un accord explicite limité au test. La rubrique des communiqués ayant renvoyé un refus est exclue.

[Rubrique examinée](https://www.marsamaroc.co.ma/fr/actualites) · [Actualité Nador West Med](https://www.marsamaroc.co.ma/fr/actualites/marsa-maroc-et-til-filiale-du-groupe-msc-concluent-un-accord-de-partenariat-portant-sur)

**Orientation proposée** — [Contact presse Marsa Maroc](https://www.marsamaroc.co.ma/fr/contact/contact-presse)

Bonjour,

Pour la rubrique Actualités et l’article du 17 février 2025 sur Nador West Med, pouvez-vous préciser par écrit si le test est autorisé ? La rubrique des communiqués est exclue.

Autorisez-vous un test interne unique par SC-Hub/2.0 via Tor sans rotation volontaire, trois requêtes HTTPS au maximum (robots.txt, liste, article), espacées d’au moins 10 s ? Traitement en mémoire, seuls des compteurs vont au modèle local. Aucun texte conservé ni publié. Quelles limites et quel crédit appliquer ? Séparément, pouvons-nous conserver titre, URL, source, date et langue en interne ?

Merci pour votre aide.

---

## Council of Supply Chain Management Professionals (CSCMP)

L’archive de presse renvoie à un PDF pour l’annonce de juin 2024. Les conditions d’adhésion ne confirment pas l’accès automatisé ni la réutilisation des communiqués. La page Media présente surtout des contenus audiovisuels.

[Rubrique examinée](https://cscmp.org/CSCMP/CSCMP/Footer/Press_Releases.aspx) · [Destination du lien du 6 juin 2024](https://cscmp.org/common/Uploaded%20files/PressReleases/CSCMP-FreightPath%20PR%20FINAL%2006Jun2024.pdf)

**Orientation proposée** — [Annuaire CSCMP](https://cscmp.org/CSCMP/Footer/Contact_Us.aspx)

Hello,

Is there a current non-member press channel with RSS, Atom or HTML releases? The June 2024 link in the archive leads to a PDF. Could you identify a recent listing and a linked HTML article?

May we run a single internal test using SC-Hub/2.0 over Tor without intentional identity changes? For HTML we would make up to three HTTPS requests at least ten seconds apart, checking robots.txt, the list and the linked article. We would process HTML in memory, pass only link counts to a local model and retain no article text. What limits and attribution apply? Separately, may we keep title, link, date, language and source internally? We would not publish this material.

Thank you for your guidance.
