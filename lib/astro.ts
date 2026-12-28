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

// Ce que la personne veut le plus en 2027 (question du parcours). Sert au teaser et au rapport.
export const ENVIES = {
  amour: { label: "L'amour", mots: "l'amour", moisDe: "mois de l'amour", mois: [2, 6] },
  argent: { label: "L'argent et le travail", mots: "l'argent et le travail", moisDe: "mois de l'argent et du travail", mois: [8, 4] },
  confiance: { label: "La confiance en moi", mots: "ta confiance en toi", moisDe: "mois de la confiance", mois: [1, 3] },
  changement: { label: "Changer de vie", mots: "changer de vie", moisDe: "mois du changement", mois: [5, 9, 1] },
} as const;
export type Envie = keyof typeof ENVIES;

export const SITUATIONS = {
  celibataire: "Célibataire",
  couple: "En couple",
  complique: "C'est compliqué",
} as const;
export type Situation = keyof typeof SITUATIONS;

// Ce que la personne attend de l'amour, et sa façon de faire : les choix proposés dépendent de sa situation.
// « mots » va dans la consigne du rapport, « promesse » dans l'offre : le rapport doit donc y répondre (lib/report.ts).
export const ATTENTES = {
  rencontrer: { label: "Rencontrer quelqu'un", mots: "rencontrer quelqu'un", promesse: "Où et comment provoquer une rencontre en 2027" },
  revoir: { label: "Revoir quelqu'un que j'ai en tête", mots: "revoir une personne à qui elle pense déjà", promesse: "Quoi faire avec la personne que tu as en tête" },
  oser: { label: "Oser dire ce que je ressens", mots: "oser dire ce qu'elle ressent", promesse: "Comment dire ce que tu ressens, avec des mots à toi" },
  temps: { label: "Prendre mon temps", mots: "prendre son temps, sans pression", promesse: "Avancer à ton rythme en amour, sans te fermer" },
  clair: { label: "Y voir plus clair", mots: "y voir plus clair dans son histoire", promesse: "Les questions à te poser pour y voir clair" },
  legerete: { label: "Retrouver de la légèreté", mots: "retrouver de la légèreté dans sa vie amoureuse", promesse: "Comment remettre de la légèreté dans ton histoire" },
  deux: { label: "Passer plus de temps à deux", mots: "passer plus de temps à deux", promesse: "Des idées concrètes pour vous retrouver à deux" },
  parler: { label: "Mieux nous parler", mots: "mieux se parler dans son couple", promesse: "Comment mieux vous parler, un sujet à la fois" },
  projet: { label: "Construire un projet ensemble", mots: "construire un projet à deux", promesse: "Quand et comment lancer un projet à deux" },
} as const;
export type Attente = keyof typeof ATTENTES;

export const APPROCHES = {
  ecrire: { label: "J'écris en premier", mots: "écrit en premier" },
  attendre: { label: "J'attends un signe", mots: "attend un signe de l'autre" },
  semblant: { label: "Je fais semblant de rien", mots: "fait semblant de rien" },
  observer: { label: "J'observe, longtemps", mots: "observe longtemps avant d'agir" },
  mots: { label: "Je le dis", mots: "le dit avec des mots" },
  service: { label: "Je rends service", mots: "rend service" },
  moments: { label: "Je propose des moments à deux", mots: "propose des moments à deux" },
  gestes: { label: "Je le montre par des gestes", mots: "le montre par des gestes" },
} as const;
export type Approche = keyof typeof APPROCHES;

const EN_APPROCHE = { question: "Quand quelqu'un te plaît, tu fais quoi ?", debut: "Quand quelqu'un lui plaît, cette personne", choix: ["ecrire", "attendre", "semblant", "observer"] } as const;
export const QUESTIONS_AMOUR: Record<Situation, { attentes: readonly Attente[]; approche: { question: string; debut: string; choix: readonly Approche[] } }> = {
  celibataire: { attentes: ["rencontrer", "revoir", "oser", "temps"], approche: EN_APPROCHE },
  complique: { attentes: ["clair", "oser", "legerete", "temps"], approche: EN_APPROCHE },
  couple: {
    attentes: ["deux", "parler", "projet", "legerete"],
    approche: { question: "Pour montrer que tu aimes, tu fais quoi ?", debut: "Pour montrer qu'elle aime, cette personne", choix: ["mots", "service", "moments", "gestes"] },
  },
};

const NOMS_MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"];

// Mois clé pour l'envie choisie : mois dont le thème correspond, puis le plus d'énergie.
// C'est le seul « mois de l'amour » du site : accueil, aperçu, email et rapport passent tous par ici.
export function moisCleCalcule(dateNaissance: string, envie: Envie): MoisCalcule {
  const cibles: readonly number[] = ENVIES[envie].mois;
  const candidats = moisDe2027(dateNaissance).filter((m) => cibles.includes(m.moisPersonnel));
  return candidats.reduce((a, b) => (b.energie > a.energie ? b : a));
}
export function moisCle(dateNaissance: string, envie: Envie): string {
  return NOMS_MOIS[moisCleCalcule(dateNaissance, envie).numero - 1];
}

export type DateCle = { date: string; mois: number; raison: "cle" | "anniversaire" | "mois" };

// Les 5 dates clés, calculées ici et non par l'IA : le rapport est écrit en plusieurs morceaux,
// et chaque morceau inventait ses propres dates. Une date = un jour dont le chiffre personnel est celui
// du chemin de vie (mois clé) ou de l'année personnelle (autres mois).
export function datesCles(dateNaissance: string, envie: Envie): DateCle[] {
  const [a, mo, j] = dateNaissance.split("-").map(Number);
  const mois = moisDe2027(dateNaissance);
  const cle = moisCleCalcule(dateNaissance, envie);
  const jourAnniversaire = mo === 2 && j === 29 ? 28 : j; // 2027 n'est pas bissextile
  // Les 9 chiffres passent en 9 jours. Le départ change selon le mois, sinon tout tomberait en début de mois.
  const jourPour = (m: MoisCalcule, chiffre: number) => {
    let jour = 5 + ((m.numero * 7) % 14);
    while (reduire(m.moisPersonnel + jour, false) !== chiffre || (m.numero === mo && jour === jourAnniversaire)) jour++;
    return jour <= 28 ? jour : jour - 18;
  };
  const choix = [
    { mois: cle.numero, jour: jourPour(cle, reduire(cheminDeVie(a, mo, j), false)), raison: "cle" as const },
    { mois: mo, jour: jourAnniversaire, raison: "anniversaire" as const },
  ];
  const autres = mois.filter((m) => m.numero !== cle.numero && m.numero !== mo).sort((a, b) => b.energie - a.energie || a.numero - b.numero);
  return [...choix, ...autres.slice(0, 3).map((m) => ({ mois: m.numero, jour: jourPour(m, anneePersonnelle(mo, j)), raison: "mois" as const }))]
    .sort((a, b) => a.mois - b.mois || a.jour - b.jour)
    .map((d) => ({ date: `${d.jour === 1 ? "1er" : d.jour} ${NOMS_MOIS[d.mois - 1]}`, mois: d.mois, raison: d.raison }));
}

// Constellations simplifiées (coordonnées sur 100 x 100) : étoiles [x, y, éclat] et traits entre étoiles.
export const CONSTELLATIONS: Record<string, { e: [number, number, number][]; l: [number, number][] }> = {
  Bélier: { e: [[12, 62, 2], [48, 44, 3], [70, 40, 2], [86, 50, 1]], l: [[0, 1], [1, 2], [2, 3]] },
  Taureau: { e: [[10, 18, 2], [40, 48, 2], [52, 58, 3], [62, 50, 1], [90, 26, 2], [46, 68, 1], [70, 78, 1]], l: [[0, 1], [1, 2], [2, 3], [3, 4], [2, 5], [5, 6]] },
  Gémeaux: { e: [[22, 12, 3], [38, 10, 3], [24, 40, 1], [42, 38, 1], [20, 70, 2], [48, 66, 2], [14, 90, 1], [56, 88, 1]], l: [[0, 2], [2, 4], [4, 6], [1, 3], [3, 5], [5, 7], [2, 3]] },
  Cancer: { e: [[50, 18, 1], [48, 46, 2], [52, 54, 1], [22, 82, 2], [82, 80, 2]], l: [[0, 1], [1, 2], [2, 3], [2, 4]] },
  Lion: { e: [[78, 18, 1], [66, 12, 1], [56, 22, 2], [58, 40, 2], [70, 50, 3], [36, 54, 2], [14, 60, 2], [32, 70, 1]], l: [[0, 1], [1, 2], [2, 3], [3, 4], [4, 5], [5, 6], [6, 7], [7, 4]] },
  Vierge: { e: [[14, 30, 1], [30, 36, 2], [46, 46, 2], [62, 40, 1], [80, 30, 1], [50, 66, 3], [36, 84, 1], [70, 80, 1]], l: [[0, 1], [1, 2], [2, 3], [3, 4], [2, 5], [5, 6], [5, 7]] },
  Balance: { e: [[50, 14, 2], [24, 46, 3], [76, 42, 2], [30, 78, 1], [70, 80, 1]], l: [[0, 1], [0, 2], [1, 2], [1, 3], [2, 4]] },
  Scorpion: { e: [[84, 12, 1], [82, 26, 2], [78, 40, 1], [66, 48, 3], [56, 58, 2], [50, 72, 1], [40, 84, 1], [24, 86, 2], [14, 76, 2]], l: [[0, 1], [1, 2], [2, 3], [3, 4], [4, 5], [5, 6], [6, 7], [7, 8]] },
  Sagittaire: { e: [[30, 30, 2], [48, 22, 1], [56, 40, 2], [38, 50, 3], [62, 60, 2], [78, 52, 1], [44, 76, 2], [20, 64, 1]], l: [[0, 1], [1, 2], [2, 3], [3, 0], [2, 4], [4, 5], [4, 6], [6, 3], [3, 7]] },
  Capricorne: { e: [[14, 26, 2], [24, 34, 1], [46, 70, 2], [64, 72, 1], [86, 40, 2], [78, 30, 1]], l: [[0, 1], [1, 2], [2, 3], [3, 4], [4, 5], [5, 0]] },
  Verseau: { e: [[86, 24, 2], [66, 26, 3], [50, 34, 2], [38, 50, 1], [26, 46, 1], [46, 62, 2], [30, 80, 1], [58, 84, 1]], l: [[0, 1], [1, 2], [2, 3], [3, 4], [3, 5], [5, 6], [5, 7]] },
  Poissons: { e: [[16, 14, 1], [22, 30, 2], [30, 50, 1], [40, 76, 3], [58, 66, 1], [72, 58, 1], [82, 50, 2], [90, 60, 1], [80, 68, 1]], l: [[0, 1], [1, 2], [2, 3], [3, 4], [4, 5], [5, 6], [6, 7], [7, 8], [8, 5]] },
};
