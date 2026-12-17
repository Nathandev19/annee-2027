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
