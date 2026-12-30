// Projets affichés dans le tableau de bord (/admin/tableau).
export type Projet = {
  cle: string;
  nom: string;
  icone: string;
  canaux: string[]; // noms des comptes tels qu'ils apparaissent dans Buffer
  site: boolean; // vrai si ses visites et ses ventes arrivent dans la table « evenements »
  adresse?: string; // site qui existe ailleurs, avec ses propres mesures : pas encore lues ici
};

export const PROJETS: Projet[] = [
  {
    cle: "astro",
    nom: "Ton année 2027",
    icone: "/tableau/astro-icone.jpg",
    canaux: ["ton.annee.2027", "Ton année 2027"],
    site: true,
  },
  {
    cle: "brumeville",
    nom: "Brumeville",
    icone: "/tableau/brumeville-icone.jpg",
    canaux: ["brumeville.fr", "Brumeville"], // TikTok, YouTube
    site: false,
  },
  {
    cle: "negoscore",
    nom: "NegoScore",
    icone: "/tableau/negoscore-icone.jpg",
    canaux: ["negoscore", "NegoScore"], // Instagram, Facebook
    site: false,
    adresse: "negoscore.fr",
  },
  {
    cle: "sniper",
    nom: "Aimera Sniper",
    icone: "/tableau/sniper-icone.jpg",
    canaux: ["sniper.cv", "sniper.toncv", "Sniper CV"], // TikTok, Instagram, Facebook
    site: false,
    adresse: "aimera.fr",
  },
];

export const projetDuCanal = (canal: string) => PROJETS.find((p) => p.canaux.includes(canal));
