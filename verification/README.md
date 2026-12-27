# Vérification avant livraison

`npm run verifier` lance, dans l'ordre :

1. **Règles de code** (`npm run lint`, oxlint) et **build** du site, qui contrôle aussi les types.
2. **Le vrai site**, en local, branché sur de faux Stripe, Supabase, OpenAI, Resend et Buffer (`faux-services.mjs`).
3. **Les parcours**, dans un navigateur réglé comme un iPhone et par appels directs : achat complet (quiz, paiement, rapport, PDF, email), paiement annulé, aperçu offert, commandes refusées, webhook reçu deux fois, panne de l'IA, suivi du trafic, page admin, tableau de bord, pages publiques.

`npm run verifier -- --sans-build` relance seulement les parcours, sur le dernier build de la vérification. À n'utiliser que si le code du site n'a pas changé depuis.

## Sans risque pour la production

Les clés sont remplacées par des valeurs bidon, et `coupe-reseau.mjs` refuse toute sortie du site vers internet. Même avec un `.env.local` rempli, rien n'est débité, écrit en base ou envoyé.

## Ce que ça ne prouve pas

- La vraie page de paiement Stripe, les vraies clés, la qualité des textes écrits par l'IA et l'arrivée réelle des emails ne sont pas testées. La vraie réponse de Buffer non plus : le faux suit sa documentation. Pour un changement qui touche à l'un d'eux, il faut en plus un essai avec les clés de test Stripe (carte 4242 4242 4242 4242), sur un environnement qui n'est pas la production.
- Le faux Supabase n'applique pas `supabase/schema.sql` : une colonne manquante en base ne se verra pas ici.

## Besoins

Node et Playwright avec Chromium (déjà présents dans les sessions Claude dans le cloud). Le site est testé sur le port 3227 ; pour en changer, `PORT_VERIFICATION=3300 npm run verifier`. Le build télécharge les polices depuis Google Fonts.
