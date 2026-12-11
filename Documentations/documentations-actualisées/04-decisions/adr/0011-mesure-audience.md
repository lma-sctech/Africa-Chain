# 0011 — Mesure d'audience (T-05)

- **Statut :** Proposé
- **Date :** 01/12/2026
- **Échéance :** revue de porte (1er mars 2027)

## Contexte

Les indicateurs de §B.8 demandent une mesure d'audience. L'architecture évite les transferts de données inutiles (la police est déjà auto-hébergée, ADR 0006) et tout bandeau de consentement pour la mesure.

## Options

1. Outil sans cookie (Plausible, ou Matomo configuré sans cookie), plus les événements métier en base (`DomainEvent`).
2. Google Analytics ou équivalent avec cookies : bandeau de consentement obligatoire, transfert hors UE.
3. Événements métier seulement, sans mesure d'audience.

## Choix proposé

Option 1, avec Plausible par défaut. Le script n'est chargé que si `NEXT_PUBLIC_PLAUSIBLE_DOMAIN` est défini. Matomo auto-hébergé reste possible si l'avis juridique préfère garder les données chez l'hébergeur.

## Conséquences

- Pas de bandeau de consentement pour la mesure ; la page « Cookies et mesure » l'explique.
- Les indicateurs métier (comptes, abonnés, liste d'attente, revendications) sont calculés en base par le module `analytics` (lot L4), quel que soit l'outil.
- Plausible est un sous-traitant à déclarer (lot L5).
