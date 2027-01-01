@AGENTS.md

# Ton année 2027 (ton2027.app)

Ce fichier dit ce qu'il faut savoir pour décider sans redemander à Nathan. S'il devient faux, corrige-le dans la même pull request que le changement. **Ce dépôt est public** : jamais de clé, mot de passe, email de client ni chiffre de vente, ici ou ailleurs dans le code.

## Le produit

- Un rapport personnel sur l'année 2027 (signe solaire + numérologie), vendu **6,99 €, une seule fois, sans abonnement**. Livré à l'écran et par email, avec un PDF, en 2 minutes environ.
- Le public vient surtout de TikTok, sur téléphone. Tout se conçoit et se vérifie d'abord sur un écran de téléphone.
- **Promesse principale : « ton mois de l'amour en 2027 »**, la même dans les vidéos, l'accueil, l'aperçu, l'email et le rapport. Ce mois dépend de la date de naissance et vient toujours de `moisCle` (`lib/astro.ts`) : ne jamais en annoncer un autre par signe.
- Parcours : choix du signe, portrait 2027 du signe offert tout de suite (sans email), date de naissance, signe révélé seulement s'il diffère de celui touché, puis trois questions sur l'amour (situation, attente, façon de faire ; les choix dépendent de la situation, `QUESTIONS_AMOUR` dans `lib/astro.ts`), prénom (on peut passer ; il est alors demandé avec la case CGV ou avec l'email gratuit), calcul, mois de l'amour et sa lecture, offre autour des 5 dates clés (mois visibles, jours cachés jusqu'à l'achat, sauf l'anniversaire), prix et bouton dès le premier écran de l'offre, case CGV affichée après l'appui, email demandé par Stripe, paiement, rapport. Les réponses servent à l'aperçu, à l'offre et au rapport. Les envies (`ENVIES`) autres que l'amour ne servent plus qu'aux anciens liens et commandes. En bas de l'aperçu, le mois clé par email pour ceux qui n'achètent pas, puis une seule relance 48 h après, annulée en cas d'achat.
- On juge un changement à ce qui fait acheter, chiffres de `/admin` à l'appui, pas au goût. Pas de conclusion sur une poignée de visiteurs.

## Limites à ne jamais franchir

- **C'est un divertissement**, et c'est écrit sur l'accueil, dans les CGV et dans les emails. Aucune promesse de voyance, aucune prédiction présentée comme certaine.
- Ne jamais viser des personnes vulnérables (deuil, maladie, détresse, dettes, rupture douloureuse) ni jouer sur la peur.
- Jamais de prédiction de maladie, d'accident, de décès ou de rupture certaine. Aucun conseil médical, juridique ou d'investissement. Ces règles sont dans `SYSTEM` (`lib/report.ts`) : on peut les renforcer, pas les affaiblir.
- Pas de faux avis, de faux compteur de ventes, de fausse promo ni de faux compte à rebours. Le décompte de l'accueil est vrai : ce sont les jours avant le 1er janvier 2027. Léa, dans l'exemple, est toujours présentée comme fictive.
- Le prix est affiché avant le paiement et il est égal au montant débité.
- La case CGV + renonciation à la rétractation reste obligatoire et décochée par défaut. Sa date part dans les métadonnées Stripe (`renonciation_retractation`) : c'est la preuve légale.
- Un client qui a payé reçoit son rapport ou est remboursé.

## Ton des textes

- Français, tutoiement, phrases courtes et concrètes, comme une amie qui connaît l'astrologie. Écriture inclusive avec le point médian quand il le faut (« né·e »).
- Rien qui sonne « IA » : pas de tiret cadratin, pas d'emoji sur le site, pas de « voyage », « univers », « vibrations », « et si… ». La liste complète est dans `SYSTEM` (`lib/report.ts`) et vaut aussi pour les textes du site.
- Visuel : nuit étoilée, or, constellations, titres en Fraunces, texte en IBM Plex Sans. Couleurs dans `:root` de `app/globals.css`.

## Où sont les choses

| Quoi | Où |
| --- | --- |
| Accueil, FAQ | `app/page.tsx` |
| Quiz, aperçu, offre, formulaire de paiement, cadeau | `app/Parcours.tsx` |
| Carte 2027, courbe, constellations | `app/Composants.tsx` |
| Page du rapport et attente | `app/rapport/[sessionId]/`, `app/VueRapport.tsx` |
| PDF | `lib/pdf.tsx`, polices dans `polices/` |
| Portraits 2027 offerts des 12 signes (écrits à l'avance) | `lib/portraits.ts` |
| Calculs du signe, de la numérologie, du mois clé et des 5 dates clés (sans IA) | `lib/astro.ts` |
| Lecture gratuite du mois clé et contenu de l'offre selon les réponses | `lib/lectures.ts` |
| Email gratuit, relance, lien qui rouvre l'offre, désinscription | `app/api/cadeau/`, `lib/lien-offre.ts`, `app/desinscription/` |
| Consigne donnée à l'IA et format du rapport | `lib/report.ts` |
| Commande : génération, email, reprise après erreur | `lib/commande.ts` |
| Prix, nom, infos légales | `lib/config.ts` |
| Création du paiement / confirmation par Stripe | `app/api/checkout/` / `app/api/stripe-webhook/` |
| Trafic et ventes | `app/admin/`, `app/api/suivi/`, `lib/suivi-client.ts` |
| Tableau de bord privé de tous les projets (vues, visiteurs, ventes) | `app/admin/tableau/`, calculs dans `lib/tableau.ts`, liste des projets dans `lib/projets.ts`, vrais titres des classements dans `lib/titres.ts` |
| Relevé quotidien des vues dans Buffer | `lib/buffer.ts`, `app/api/releve/`, horaire dans `vercel.json` |
| Tables de la base | `supabase/schema.sql` |
| Vérification avant livraison | `verification/` |
| Pages exigées par Google pour publier sur la chaîne YouTube Brumeville (sans lien avec le produit) | `app/brumeville/`, outil d'envoi dans `tiktok/youtube/publier.py` |
| Images et vidéos TikTok | `tiktok/` (indépendant du site) |

## Conventions du code

- Next.js (App Router), React, TypeScript strict, CSS simple. Pas de Tailwind ni de bibliothèque d'interface ; on évite d'ajouter des dépendances.
- Noms et commentaires en français. Un commentaire explique pourquoi, pas quoi.
- Le prix ne s'écrit jamais en dur dans le site : `PRIX_AFFICHE` et `PRIX_CENTIMES` (`lib/config.ts`).
- Les clients Stripe, Supabase et Resend se créent dans `lib/clients.ts`, côté serveur seulement.
- `assurerRapport` (`lib/commande.ts`) est appelée à la fois par le webhook et par la page du rapport. La clé primaire `session_id` garantit une seule génération et un seul email : ne pas casser ça.
- L'aperçu gratuit et le rapport payé montrent la même courbe d'énergie (`moisDe2027`).
- Une étape du quiz est comptée quand son écran s'affiche, pas quand on y répond : qui part devant une question manque à la ligne suivante de `/admin`.
- Une nouvelle étape du suivi se déclare dans `ETAPES` (`app/api/suivi/route.ts`) et dans `TUNNEL` (`app/admin/page.tsx`).
- Changer la base = modifier `supabase/schema.sql` **et** appliquer le changement dans Supabase avant la mise en ligne.

## Vérifier avant de livrer

```
npm ci
npm run verifier
```

Lance les règles de code, le build, puis de vrais parcours client sur le site avec de faux Stripe, Supabase, OpenAI, Resend et Buffer. Aucune clé nécessaire, aucun service réel touché, moins d'une minute.

- Obligatoire avant toute pull request qui touche au site. Écris le résultat dans la description.
- Pour un changement visible, regarde aussi les captures dans `verification/captures/`.
- Un nouveau comportement du tunnel d'achat = un nouveau contrôle dans `verification/verifier.mjs`.
- Un contrôle qui échoue se corrige dans le site, sauf si le comportement voulu a changé. On ne le retire pas pour passer au vert.

Détails et limites : `verification/README.md`.

## Mise en ligne

- Vercel : fusionner dans `main` met en ligne sur ton2027.app. Il n'y a pas d'étape entre les deux.
- Donc : une branche, une pull request, `npm run verifier` au vert, puis l'accord de Nathan pour fusionner.
- Nathan ne code pas : décris-lui un changement en une ou deux phrases, par ce qu'un visiteur verra.

## Variables d'environnement

Elles vivent dans Vercel et c'est Nathan qui saisit les secrets. Ne jamais demander, afficher ni enregistrer une valeur.

| Nom | Rôle |
| --- | --- |
| `NEXT_PUBLIC_SITE_URL` | Adresse du site (retours de Stripe, liens des emails) |
| `STRIPE_SECRET_KEY`, `STRIPE_WEBHOOK_SECRET` | Paiement |
| `SUPABASE_URL`, `SUPABASE_SERVICE_ROLE_KEY` | Base de données |
| `OPENAI_API_KEY` | Écriture du rapport |
| `OPENAI_MODEL`, `OPENAI_EFFORT` | Facultatifs : modèle et niveau de réflexion (valeurs par défaut dans `lib/report.ts`) |
| `ANTHROPIC_API_KEY` | Utilisée seulement si `OPENAI_API_KEY` est absente |
| `RESEND_API_KEY`, `EMAIL_EXPEDITEUR` | Emails |
| `BUFFER_API_KEY` | Facultative : lecture des vues pour le tableau de bord. Sans elle, il montre seulement visiteurs et ventes |
| `BUFFER_API_KEY_BRUMEVILLE` | Facultative : clé du deuxième compte Buffer, celui de Brumeville (un compte gratuit s'arrête à 3 réseaux). Sans elle, les vues de Brumeville ne remontent pas |
| `BUFFER_API_KEY_NEGOSCORE`, `BUFFER_API_KEY_SNIPER` | Facultatives : clés des comptes Buffer de NegoScore et d'Aimera Sniper. Sans elles, leurs vues ne remontent pas |
| `PRIX_CENTIMES` | Facultatif, 699 par défaut |
| `ADMIN_MOT_DE_PASSE` | Accès à `/admin` |
| `LEGAL_NOM`, `LEGAL_SIRET`, `LEGAL_ADRESSE`, `LEGAL_EMAIL` | Mentions légales et CGV |
