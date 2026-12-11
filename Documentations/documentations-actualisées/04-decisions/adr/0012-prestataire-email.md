# 0012 — Prestataire d'e-mail et de newsletter (T-06)

- **Statut :** Proposé
- **Date :** 01/12/2026
- **Échéance :** S12 de la phase 0 (22 février 2027), après le pilote de newsletter C6

## Contexte

La newsletter par persona (HUB-12) et les e-mails transactionnels (inscription, lien magique) demandent un prestataire. Le pilote C6 de la phase 0 utilise déjà un outil d'envoi.

## Options

1. Brevo ou un équivalent européen, le même que le pilote C6 s'il convient.
2. Un prestataire américain (Mailchimp, SendGrid…) : transfert hors UE.
3. Un serveur SMTP en propre : délivrabilité à la charge de l'équipe.

## Choix proposé

Option 1. Le code passe par une interface `EmailProvider` (`newsletter/providers.py`). En local, l'implémentation SMTP envoie vers Mailpit. Le connecteur du prestataire choisi s'ajoute sans toucher au reste.

## Conséquences

- La désinscription est synchronisée avec le prestataire (webhook ou API).
- Le prestataire est un sous-traitant à déclarer (lot L5).
- La double confirmation et l'en-tête `List-Unsubscribe` sont gérés par Africa-Chain, quel que soit le prestataire.
