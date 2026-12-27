-- À coller une fois dans Supabase > SQL Editor.
create table if not exists rapports (
  session_id text primary key,          -- id de la session Stripe Checkout
  email text not null,
  prenom text not null,
  date_naissance date not null,
  statut text not null default 'en_cours', -- en_cours | pret | erreur
  contenu jsonb,
  email_envoye boolean not null default false,
  erreur text,
  cree_le timestamptz not null default now(),
  maj_le timestamptz not null default now()
);
-- Accès uniquement côté serveur (clé service_role) : on active RLS sans politique publique.
alter table rapports enable row level security;

-- Suivi du trafic (page /admin). Une ligne par étape franchie par un visiteur.
create table if not exists evenements (
  id bigserial primary key,
  visiteur text not null,               -- id anonyme stocké dans le navigateur
  etape text not null,                  -- accueil | portrait | prenom | date | signe | envie | coeur | apercu | paiement | annule | achat
  source text,                          -- tiktok | instagram | google | direct | ...
  referent text,                        -- domaine du site d'origine
  utm_source text,
  utm_medium text,
  utm_campaign text,
  utm_content text,
  appareil text,                        -- mobile | ordinateur
  montant integer,                      -- en centimes, pour les achats
  commande text unique,                 -- session Stripe, pour ne compter un achat qu'une fois
  cree_le timestamptz not null default now()
);
create index if not exists evenements_cree_le on evenements (cree_le);
alter table evenements enable row level security;
