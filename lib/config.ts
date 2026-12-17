export const PRIX_CENTIMES = Number(process.env.PRIX_CENTIMES ?? 699);
export const PRIX_AFFICHE = (PRIX_CENTIMES / 100).toFixed(2).replace(".", ",") + " €";
export const SITE_URL = process.env.NEXT_PUBLIC_SITE_URL ?? "http://localhost:3000";
export const NOM_PRODUIT = "Ton année 2027";

// Infos légales obligatoires (à remplir dans les variables d'environnement Vercel).
export const LEGAL = {
  nom: process.env.LEGAL_NOM ?? "[Ton nom et prénom]",
  siret: process.env.LEGAL_SIRET ?? "[Ton SIRET]",
  adresse: process.env.LEGAL_ADRESSE ?? "[Ton adresse]",
  email: process.env.LEGAL_EMAIL ?? "[Ton email de contact]",
};
