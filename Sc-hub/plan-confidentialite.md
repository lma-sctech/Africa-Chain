# Lot 4 bis — Confidentialité de SC-Hub

## Décision

Le catalogue est consultable et modifiable. Seuls les deux profils fictifs Atlas sont exécutables. La découverte externe reste bloquée, y compris si la sonde réussit. Le résultat d’un test de passerelle ne prouve ni l’anonymat d’un opérateur ni la confidentialité d’un futur transfert de données. Voir [la recette](validation-confidentialite.md).

## Flux et frontières

| Origine | Destination permise | Contrôle |
|---|---|---|
| Navigateur | Portail sur la boucle locale Windows | Session Django et CSRF. Aucun chargement de page du catalogue |
| Next.js | API Django | Réseau applicatif interne |
| Django et horloge | PostgreSQL | Réseau de données interne. Horloge limitée à ce réseau |
| Tunnel | Ubuntu par SSH et passerelle Nginx privée | Identités Tailscale et clé vérifiées. Seuls les appels de service sont transférés |
| Agent et Scrapy | Boucle locale propre au conteneur | Docker sans réseau externe, système en lecture seule. Contrôle de l’isolation au démarrage et avant travail |
| Socket local | Relais sc-hub-local | Le relais utilise le réseau hôte et vise uniquement les deux ports de boucle locale. Il refuse les autres chemins, les redirections et la transmission des en-têtes arbitraires |
| Relais local | Django ou Ollama | Jeton réservé aux actions de l’agent. Accès modèle limité aux états et à la conversation locale Qwen prévue |
| Socket de diagnostic | Relais sc-hub-diagnostic | Accepte uniquement une demande vide de contrôle. Réseau Docker interne existant, sans accès au catalogue |
| Diagnostic | Service HTTPS de vérification du projet Tor | Une destination constante, validation TLS, aucun suivi de redirection, aucune donnée de campagne. Un échec ne déclenche aucun essai direct |

Le relais local n’est pas un filtre réseau général de l’hôte. Sa limitation aux deux services locaux repose sur son code. Les autres services Ubuntu conservent leurs propres routages. La navigation manuelle, les téléchargements de maintenance, les registres Docker et les journaux système sont hors garantie de confidentialité du collecteur.

## Commande et état

L’administrateur envoie un POST authentifié et protégé par CSRF à `/api/v1/infrastructure/verify`. Django consolide les demandes simultanées. L’agent récupère une commande à usage unique lors de sa prochaine prise de travail. Les demandes expirent après 35 secondes. Un nouveau contrôle est limité à une fois par 30 secondes. Si une tâche lourde est déjà en cours, relancer après sa clôture si le délai a expiré.

Le GET `/api/v1/infrastructure/status` expose `privacy`. La présence de l’agent expire après 30 secondes et les signaux techniques après 35 secondes. Un résultat de sonde est valable au maximum cinq minutes. Le serveur n’enregistre que le verdict, la date et l’état courant. Une reconnexion impose une nouvelle vérification. Le contrôle externe reste manuel tant qu’aucune collecte réelle n’est autorisée. Aucune adresse de sortie ne doit être enregistrée.

Le champ `collection_allowed` reste faux. Un état inconnu, expiré, hors ligne ou une sonde réussie ne peut déclencher une campagne externe. Le filtre de sélection Django, la prise de tâche et le moteur de collecte refusent les sources hors Atlas. Les échéances interdites sont ignorées et ne sont pas rattrapées.

## Conditions pour une future ouverture

Un changement de code et une nouvelle recette seront nécessaires. Aucun bouton ne lève le blocage. Les conditions cumulatives sont les suivantes.

1. Périmètre et autorisations confirmés pour chaque source, y compris le mode d’accès, le contenu, les délais et les extraits.
2. Trajet réel validé de bout en bout sur une cible de recette autorisée, avec contrôle DNS indépendant, validation de la destination effective et de chaque redirection, sans accès interne, sans transmission des secrets ni sortie directe.
3. Tests négatifs sur perte du lien, arrêt de la passerelle, panne DNS, expiration du contrôle, redémarrage et changement réseau. Qualification avant lancement, renouvellement au plus tard toutes les cinq minutes pendant l’activité et arrêt immédiat si un contrôle échoue.
4. Un refus du site suspend sa collecte. Aucune tentative de contournement. Les conditions de reprise sont celles de la source.
5. Rotation privée du mot de passe Ubuntu divulgué, vérification des accès et validation de la reprise physique.

## Exploitation et retour arrière

Les journaux applicatifs Docker utilisent le pilote local avec rotation. Les journaux SSH et de sécurité sont conservés. Les erreurs de collecte n’exposent plus le texte brut des exceptions. Ne pas copier les secrets dans les rapports.

Pour renouveler les secrets techniques, lancer `powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File infra/rotate.ps1` depuis Sc-hub, sans campagne ni règle active. Une nouvelle connexion au portail peut être nécessaire. Si une rotation est interrompue, vérifier la cohérence de PostgreSQL et du fichier local en attente avant toute nouvelle tentative.

En cas de panne, arrêter le tunnel SC-Hub, conserver la base et garder les sources réelles bloquées. Les images locales et distante portent le tag pre-4bis. Les configurations de référence sont dans backup.local/4bis sur le PC et /root/sc-hub-pre-4bis sur Ubuntu. Préserver les secrets renouvelés. Pour une restauration du pilote ancien, conserver le tunnel arrêté tant que l’isolation n’est pas rétablie. Ne jamais remettre en ligne un ancien lanceur en réseau hôte pour une collecte externe. Restaurer les composants compatibles ensemble, vérifier l’isolation puis rejouer les contrôles Atlas. Le retour arrière complet n’a pas été exécuté sur le poste en service.
