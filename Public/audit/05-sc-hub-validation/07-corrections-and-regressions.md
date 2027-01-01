# Correctifs et non-régression

## Modifications sur Sc-hub

Seul le fichier d’origine `~/sc-hub-1/scrapy/sc-hub-agent.py` a été remplacé, après validation de la copie et comparaison des empreintes des 19 fichiers sauvegardés. Le remplacement atomique conserve les permissions 0750. Aucune modification du spider, du gestionnaire de campagnes, des services existants ou des règles réseau. Le banc supplémentaire est sous `~/sc-hub-1/tests/validation-multisite/`.

| Cycle | Déclencheur | Correction et vérification |
|---|---|---|
| 1 | La synthèse initiale retourne HTTP 200 avec une génération coupée à 4 096 tokens | Vérifier la fin de génération et le texte, demander des réponses courtes. Les relectures D1 et D2 terminent les quatre appels. Les deux sites de multi1 sont analysés mais une synthèse mentionne un agenda absent des données. |
| 2 | Titres reformulés, contenu non étayé et séparateurs de lignes littéraux | Réinsérer le titre Scrapy dans les analyses individuelles, demander un extrait et corriger les séparateurs dans le rapport et la préparation de la synthèse. D3 et D4 terminent les quatre appels. Multi2 retourne discovery_completed mais la validation indépendante échoue. La synthèse du site B omet son nom et mentionne des dates d’événements absentes. |
| 3 | Une consigne seule ne garantit pas la fidélité des synthèses | Encadrer la dernière réponse par un schéma JSON, vérifier les choix sur l’hôte puis composer le rapport texte. D5 et D6 réussissent, avec vérification des trois titres, trois extraits et trois sélecteurs à chaque passage. Multi3 valide les deux sites avant remplacement. |

## Contrat de la version retenue

La commande de campagne, les statuts existants et les noms des fichiers de sortie sont conservés. Le format de la synthèse dans analysis.txt évolue. Chaque page comporte le titre et l’URL provenant de Scrapy, un extrait, un champ et une hypothèse de rôle. La synthèse est suivie des analyses individuelles.

Qwen reçoit les analyses par page et choisit un extrait et un champ parmi les observations de cette page, une hypothèse de rôle, une page prioritaire et un contrôle proposé. Les options comprennent au maximum les cinq premiers extraits distincts issus de la description et des intertitres, limités à 160 caractères chacun, et cinq sélecteurs distincts. Si la page ne fournit pas ces informations, le choix est explicitement indisponible. Ce bornage concerne la synthèse. Les candidats de structure restent dans les données de découverte.

L’agent vérifie les clés et les choix avant le rendu. Il refuse les sorties vides, tronquées, inachevées ou hors schéma. La dernière requête emploie les [sorties structurées d’Ollama](https://docs.ollama.com/capabilities/structured-outputs), testées avec la version locale 0.40.25 et qwen3.5:4b. La synthèse est plus contrainte et moins narrative. Les limites de mots sont des consignes. Un rôle ou une priorité proposés par le modèle restent à apprécier humainement. Les commentaires libres des analyses individuelles nécessitent aussi une relecture.

## Cas de contrôle

Les simulations finales rejettent cinq sorties invalides, dont une sélection de champ inventé, et acceptent le cas nominal. Le test d’instruction parasite est passé avec le modèle réel. Le HTTP 400 simulé est identifié à la deuxième page. Le texte d’une page déjà traitée reste disponible dans le banc lors d’un échec. Cette sauvegarde intermédiaire n’est pas ajoutée au fonctionnement normal de l’agent.

## Sauvegarde et retour arrière

Le fichier d’origine se trouve dans backups/sc-hub-agent.py et la différence exacte dans diagnostics/agent3.diff. Pour un retour arrière ultérieur, vérifier que le fichier en service correspond encore à runner/candidate3.py, conserver toute modification plus récente, puis restaurer la sauvegarde sous le même propriétaire et avec le mode 0750 par remplacement atomique. Ce retour arrière réintroduirait l’acceptation des sorties tronquées. Aucun retour arrière réalisé.
