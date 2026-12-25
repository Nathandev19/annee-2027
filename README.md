# Ton année 2027

Site de vente d'un horoscope 2027 personnalisé (divertissement), généré par Claude.

## Parcours client
1. Page d'accueil : prénom, date de naissance, email, case CGV + renonciation au droit de rétractation.
2. Paiement Stripe Checkout (6,99 € par défaut, variable `PRIX_CENTIMES`).
3. Retour sur `/rapport/<session>` : le rapport s'écrit (environ 1 minute), puis s'affiche. Bouton « Enregistrer en PDF ».
4. Le webhook Stripe lance aussi la génération et envoie le lien par email (Resend), même si le client ferme l'onglet.

## Mise en ligne
1. Supabase : nouveau projet, coller `supabase/schema.sql` dans SQL Editor, récupérer l'URL et la clé `service_role`.
2. Stripe : activer le compte, récupérer la clé secrète. Ajouter un webhook vers `https://ton-domaine.fr/api/stripe-webhook`, événement `checkout.session.completed`, récupérer son secret.
3. Anthropic Console : créer une clé API et ajouter du crédit (environ 0,15 € par rapport).
4. Resend : vérifier ton domaine, créer une clé API.
5. Vercel (plan Pro, obligatoire pour un usage commercial) : importer ce dépôt, remplir les variables de `.env.example`, brancher le domaine.
6. Tester avec les clés de test Stripe (carte 4242 4242 4242 4242), puis passer en clés live.

## Local
`npm install` puis `npm run dev` avec un fichier `.env.local`.

## Avant de livrer
`npm run verifier` teste le site et le tunnel d'achat de bout en bout, sans clé ni vrai service (voir `verification/README.md`). Les règles du projet sont dans `CLAUDE.md`.
