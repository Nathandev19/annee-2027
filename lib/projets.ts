// Projets affichés dans le tableau de bord (/admin/tableau).
export type Projet = {
  cle: string;
  nom: string;
  teinte: string; // couleur discrète de la courbe et de la case Revenu
  icone: string;
  image: string;
  canaux: string[]; // noms des comptes tels qu'ils apparaissent dans Buffer
  site: boolean; // vrai si ses visites et ses ventes arrivent dans la table « evenements »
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
    canaux: [], // à remplir quand le compte sera relié à Buffer
    site: false,
  },
];

export const projetDuCanal = (canal: string) => PROJETS.find((p) => p.canaux.includes(canal));
