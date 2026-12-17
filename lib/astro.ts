// Calculs déterministes : signe solaire et numérologie.
// Ils ne dépendent pas de l'IA, donc ils sont toujours justes et identiques.

export type Signe = {
  nom: string;
  element: "Feu" | "Terre" | "Air" | "Eau";
  planete: string;
};

const SIGNES: { nom: string; debut: [number, number]; element: Signe["element"]; planete: string }[] = [
  { nom: "Capricorne", debut: [12, 22], element: "Terre", planete: "Saturne" },
  { nom: "Verseau", debut: [1, 20], element: "Air", planete: "Uranus" },
  { nom: "Poissons", debut: [2, 19], element: "Eau", planete: "Neptune" },
  { nom: "Bélier", debut: [3, 21], element: "Feu", planete: "Mars" },
  { nom: "Taureau", debut: [4, 20], element: "Terre", planete: "Vénus" },
  { nom: "Gémeaux", debut: [5, 21], element: "Air", planete: "Mercure" },
  { nom: "Cancer", debut: [6, 21], element: "Eau", planete: "la Lune" },
  { nom: "Lion", debut: [7, 23], element: "Feu", planete: "le Soleil" },
  { nom: "Vierge", debut: [8, 23], element: "Terre", planete: "Mercure" },
  { nom: "Balance", debut: [9, 23], element: "Air", planete: "Vénus" },
  { nom: "Scorpion", debut: [10, 23], element: "Eau", planete: "Pluton" },
  { nom: "Sagittaire", debut: [11, 22], element: "Feu", planete: "Jupiter" },
];

export function signeSolaire(mois: number, jour: number): Signe {
  // On cherche le dernier signe dont la date de début est <= à la date de naissance.
  const ordre = [...SIGNES.slice(1), SIGNES[0]]; // Verseau ... Capricorne (déc.)
  let trouve = SIGNES[0]; // par défaut Capricorne (début janvier)
  for (const s of ordre) {
    const [m, j] = s.debut;
    if (mois > m || (mois === m && jour >= j)) trouve = s;
  }
  return { nom: trouve.nom, element: trouve.element, planete: trouve.planete };
}

function sommeChiffres(n: number): number {
  return String(n)
    .split("")
    .reduce((a, c) => a + Number(c), 0);
}

function reduire(n: number, garderMaitres: boolean): number {
  while (n > 9) {
    if (garderMaitres && (n === 11 || n === 22 || n === 33)) return n;
    n = sommeChiffres(n);
  }
  return n;
}

export function cheminDeVie(annee: number, mois: number, jour: number): number {
  return reduire(sommeChiffres(jour) + sommeChiffres(mois) + sommeChiffres(annee), true);
}

export function anneePersonnelle(mois: number, jour: number, annee = 2027): number {
  return reduire(sommeChiffres(jour) + sommeChiffres(mois) + sommeChiffres(annee), false);
}

// Chiffres porte-bonheur stables pour une même personne.
export function chiffresPorteBonheur(annee: number, mois: number, jour: number): number[] {
  let graine = annee * 372 + mois * 31 + jour;
  const res = new Set<number>([anneePersonnelle(mois, jour)]);
  while (res.size < 4) {
    graine = (graine * 1103515245 + 12345) % 2147483648;
    res.add((graine % 33) + 1);
  }
  return [...res];
}

export type Profil = {
  prenom: string;
  dateNaissance: string; // AAAA-MM-JJ
  signe: Signe;
  cheminDeVie: number;
  anneePersonnelle: number;
  chiffres: number[];
};

export function profilDepuis(prenom: string, dateNaissance: string): Profil {
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(dateNaissance);
  if (!m) throw new Error("Date de naissance invalide");
  const [a, mo, j] = [Number(m[1]), Number(m[2]), Number(m[3])];
  const d = new Date(Date.UTC(a, mo - 1, j));
  if (d.getUTCMonth() !== mo - 1 || d.getUTCDate() !== j || a < 1920 || a > 2020) {
    throw new Error("Date de naissance invalide");
  }
  return {
    prenom,
    dateNaissance,
    signe: signeSolaire(mo, j),
    cheminDeVie: cheminDeVie(a, mo, j),
    anneePersonnelle: anneePersonnelle(mo, j),
    chiffres: chiffresPorteBonheur(a, mo, j),
  };
}

export const SENS_ANNEE: Record<number, string> = {
  1: "Le grand départ : tout recommence, c'est l'année pour lancer ce que tu repousses.",
  2: "Les liens : patience, alliances et relations qui comptent vraiment.",
  3: "L'expression : créativité, visibilité, tu te montres enfin.",
  4: "Les fondations : discipline, travail concret, tu construis du solide.",
  5: "Le mouvement : changements, voyages, liberté retrouvée.",
  6: "Le foyer : amour, famille, responsabilités qui donnent du sens.",
  7: "L'introspection : tu ralentis pour comprendre ce que tu veux vraiment.",
  8: "La récolte : argent, ambition, reconnaissance de tes efforts.",
  9: "La fin d'un cycle : tu lâches ce qui ne te sert plus pour faire de la place.",
};

export const GLYPHES: Record<string, string> = {
  Bélier: "♈", Taureau: "♉", Gémeaux: "♊", Cancer: "♋", Lion: "♌", Vierge: "♍",
  Balance: "♎", Scorpion: "♏", Sagittaire: "♐", Capricorne: "♑", Verseau: "♒", Poissons: "♓",
};
// U+FE0E force l'affichage en symbole (sinon iPhone affiche un emoji coloré).
for (const k of Object.keys(GLYPHES)) GLYPHES[k] += "\uFE0E";

// Thème de chaque mois personnel (numérologie : année personnelle + numéro du mois).
export const THEME_MOIS: Record<number, string> = {
  1: "Nouveau départ",
  2: "Patience et liens",
  3: "Expression et visibilité",
  4: "Effort et fondations",
  5: "Changement et liberté",
  6: "Cœur et foyer",
  7: "Pause et réflexion",
  8: "Récolte et ambition",
  9: "Bilan et lâcher-prise",
};

const ENERGIE_MOIS: Record<number, number> = { 1: 4, 2: 2, 3: 4, 4: 3, 5: 4, 6: 3, 7: 2, 8: 5, 9: 3 };

export type MoisCalcule = { numero: number; moisPersonnel: number; theme: string; energie: number; anniversaire: boolean };

// Courbe d'énergie déterministe : la même dans l'aperçu gratuit et dans le rapport payant.
export function moisDe2027(dateNaissance: string): MoisCalcule[] {
  const [, mo, j] = dateNaissance.split("-").map(Number);
  const ap = anneePersonnelle(mo, j);
  return Array.from({ length: 12 }, (_, i) => {
    const numero = i + 1;
    const mp = reduire(ap + numero, false);
    const anniversaire = numero === mo;
    return { numero, moisPersonnel: mp, theme: THEME_MOIS[mp], energie: anniversaire ? 5 : ENERGIE_MOIS[mp], anniversaire };
  });
}
