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
  etape text not null,                  -- accueil | portrait | prenom | date | signe | envie | coeur | attente | approche | apercu | offre | bouton | incomplet | paiement | cadeau | annule | achat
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

-- Tableau de bord (page /admin/tableau) : copie des publications lues dans Buffer.
create table if not exists publications (
  id text primary key,                  -- id du post dans Buffer
  canal text not null,                  -- nom du compte dans Buffer, relié à un projet dans lib/projets.ts
  reseau text not null,                 -- tiktok | instagram | facebook | youtube
  texte text not null default '',
  vignette text,
  lien text,
  statut text not null,                 -- sent | scheduled
  date timestamptz not null,            -- publication, ou date prévue
  maj_le timestamptz not null default now()
);
alter table publications enable row level security;

-- Compteurs cumulés d'une publication, un par jour. Buffer les oublie après 30 jours, nous non.
create table if not exists releves (
  publication_id text not null references publications (id) on delete cascade,
  jour date not null,
  vues integer not null default 0,
  jaime integer not null default 0,
  commentaires integer not null default 0,
  partages integer not null default 0,
  primary key (publication_id, jour)
);
create index if not exists releves_jour on releves (jour);
alter table releves enable row level security;

-- Journal des lectures de Buffer : évite d'en lancer trop et garde la dernière erreur.
create table if not exists lectures (
  id uuid primary key default gen_random_uuid(),
  ok boolean,                           -- vide tant que la lecture n'est pas finie
  message text,
  cree_le timestamptz not null default now()
);
create index if not exists lectures_cree_le on lectures (cree_le);
alter table lectures enable row level security;
