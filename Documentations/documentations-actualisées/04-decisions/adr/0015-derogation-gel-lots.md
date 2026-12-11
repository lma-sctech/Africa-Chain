# 0015 — Dérogation au gel de la phase 0 pour les lots L1 à L5

- **Statut :** Accepté le 01/12/2026 (décision du porteur, à reporter au journal §A.7)
- **Date :** 01/12/2026

## Contexte

Le plan de phase 0 gèle le code jusqu'à la revue de porte du 1er mars 2027. L'ADR 0000 a levé ce gel pour le seul sprint 0. Le 1er décembre 2026, le porteur a demandé que tout le développement, jusqu'au lot L5, soit planifié et engagé sans attendre la revue de porte.

Les décisions de phase 0 qui conditionnent les lots ne sont pas encore prises : Q-01, Q-02, Q-03, Q-07, Q-08, les éléments de Q-21 qui concernent le domaine et l’identité visuelle, ainsi que T-04 à T-08.

## Options

1. Conserver le gel jusqu'au 1er mars 2027. Le développement commence alors le 15 mars.
2. Lever le gel pour les lots L1 à L5 et coder les décisions ouvertes comme des valeurs par défaut prudentes et paramétrables.
3. Lever le gel et deviner les décisions dans le code.

## Choix

Option 2, sous les conditions suivantes.

- **Une branche par lot** (`lot1/socle` à `lot5/lancement`), avec une PR vers `main`. La fusion est toujours faite par un humain.
- **Valeurs par défaut prudentes.** Chacune se règle par des données ou de la configuration :
- **Aucune valeur métier provisoire enfouie dans le code applicatif.** Les taxonomies et contenus viennent de la base/CMS ; les paramètres de déploiement viennent de la configuration ou de l’environnement. Les traductions d’interface restent dans les catalogues i18n. Toute exception requise par une contrainte du framework doit être documentée et ne doit pas introduire de contenu métier fictif.
- **Données de démonstration isolées.** Les fixtures sont réservées aux tests et au développement ; aucun contenu ou enregistrement métier fictif n’est chargé automatiquement dans un environnement public.

| Décision | Valeur par défaut | Où elle se règle |
| --- | --- | --- |
| Q-01 marché | Maroc seul | Taxon pays : seul `MA` est actif |
| Q-18 / T-10 langues | Français rempli ; arabe et anglais structurés, à relire | Langues actives via configuration ; traductions dans `messages/`, libellés `label_ar` et `label_en` |
| Q-03 personas | P1 à P8 tous actifs | Taxon persona, champ `is_active` |
| Q-07 règle de reprise | « Titre et lien » pour toutes les sources | Réglage éditable `Source.reuse_rule`, pas une constante applicative |
| Q-02 rythme éditorial | Hebdomadaire | Réglage `NEWSLETTER_RHYTHM` |
| Q-08 seuils | Aucun seuil ; indicateurs bruts | Table `Threshold`, vide |
| Q-21 nom | Africa-Chain, retenu comme nom de projet et de dépôt le 11/12/2026 | Nom centralisé dans les réglages ; domaine et identité visuelle restent à valider |
| T-04 hébergement | Aucun ; stockage S3 simulé par MinIO en local | Configuration d’environnement ; MinIO reste local |
| T-05 mesure | Plausible, désactivé sans domaine configuré | `NEXT_PUBLIC_PLAUSIBLE_DOMAIN` |
| T-06 e-mail | SMTP (Mailpit) en local derrière une interface de prestataire | Configuration d’environnement et `newsletter/providers.py` |
| T-07 IA | Option A : pas d'IA en V1.0 | — |
| T-08 score | Option A : provenance et palier, aucun chiffre affiché | Composant `FicheProvenance` |

- **Rien n'est publié.** Aucune collecte réelle n'est diffusée publiquement avant l'avis juridique (Q-07) et le choix de l'hébergeur (T-04). Les collectes réelles restent en local.

## Conséquences

- Les documents de phase 0 (ADR 0009 à 0014, fiches, spécification v3, contrat d'API) sont rédigés en parallèle des lots et en restent la référence.
- Si une décision diffère de la valeur par défaut, le changement est fait par une PR de configuration ou de données. Si un changement de code devient nécessaire, il est signalé dans le rapport du lot concerné.
- Le risque principal est de développer des écrans que la spécification v3 ou les entretiens C1 remettront en cause. Les lots suivent donc la spécification v3 dès qu'elle existe.
- À la date de cet ADR, `claude-engineering/`, `Documentations/` et `maquette-v2/`
  ne sont pas modifiés par les lots autorisés ici.

## État d'implémentation vérifié le 10/12/2026

Cet ADR consigne les décisions et valeurs de configuration cibles ; il ne constitue pas
une preuve que chaque composant est déjà livré. Dans le dépôt examiné à cette date,
`docker-compose.yml` ne déclare pas MinIO, et les chemins `newsletter/providers.py` et
`FicheProvenance` ne sont pas présents dans le code applicatif. Plausible n'est pas
configuré dans le frontend observé. Ces éléments restent des travaux à réaliser avant
d'être documentés comme implémentés. L'état livré est décrit dans
`Documentations/docs/architecture-et-modele-de-donnees.md`.
