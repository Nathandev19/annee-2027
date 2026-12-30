// Projets affichés dans le tableau de bord (/admin/tableau).
export type Projet = {
  cle: string;
  nom: string;
  teinte: string; // couleur discrète de la courbe et de la case Revenu
  icone: string;
  image: string;
  canaux: string[]; // noms des comptes tels qu'ils apparaissent dans Buffer
  site: boolean; // vrai si ses visites et ses ventes arrivent dans la table « evenements »
  adresse?: string; // site qui existe ailleurs, avec ses propres mesures : pas encore lues ici
};

export const PROJETS: Projet[] = [
  {
    cle: "astro",
    nom: "Ton année 2027",
    teinte: "#c4b183",
    icone: "/tableau/astro-icone.jpg",
    image: "/tableau/astro.jpg",
    canaux: ["ton.annee.2027", "Ton année 2027"],
    site: true,
  },
  {
    cle: "brumeville",
    nom: "Brumeville",
    teinte: "#c39a82",
    icone: "/tableau/brumeville-icone.jpg",
    image: "/tableau/brumeville.jpg",
    canaux: ["brumeville.fr", "Brumeville"], // TikTok, YouTube
    site: false,
  },
  {
    cle: "negoscore",
    nom: "NegoScore",
    teinte: "#93a0cf",
    icone: "/tableau/negoscore-icone.jpg",
    image: "/tableau/negoscore.jpg",
    canaux: ["negoscore", "NegoScore"], // Instagram, Facebook
    site: false,
    adresse: "negoscore.fr",
  },
  {
    cle: "sniper",
    nom: "Aimera Sniper",
    teinte: "#a9bd84",
    icone: "/tableau/sniper-icone.jpg",
    image: "/tableau/sniper.jpg",
    canaux: ["sniper.cv", "sniper.toncv", "Sniper CV"], // TikTok, Instagram, Facebook
    site: false,
    adresse: "aimera.fr",
  },
];

export const projetDuCanal = (canal: string) => PROJETS.find((p) => p.canaux.includes(canal));
