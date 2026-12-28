// Lecture gratuite du mois clé, montrée avant l'offre et reprise dans l'email. Écrite à l'avance : aucun appel à l'IA.
import { ENVIES, Envie, moisCleCalcule, Situation } from "./astro";

// Par envie, puis par chiffre du mois (les chiffres possibles sont ceux de ENVIES[envie].mois).
const LECTURES: Record<Envie, Record<number, string>> = {
  amour: {
    2: "C'est le mois où ton chiffre parle des liens. Le rythme ralentit, on s'écoute mieux, et une conversation calme peut t'apporter plus que dix messages.",
    6: "C'est le mois où ton chiffre parle du cœur et du foyer. Les gestes du quotidien comptent plus que les grandes déclarations, et tu vois mieux qui te fait vraiment une place.",
  },
  argent: {
    4: "C'est le mois où ton chiffre parle de bases solides. Tu remets de l'ordre, tu finis ce qui traîne et tu sais mieux où tu vas.",
    8: "C'est le mois où ton chiffre parle de récolte. Ce que tu as déjà fait se voit mieux, et c'est un bon moment pour demander ce que tu repousses.",
  },
  confiance: {
    1: "C'est le mois où ton chiffre parle de départ. Tu oses plus facilement une première fois, même petite, sans attendre l'avis de tout le monde.",
    3: "C'est le mois où ton chiffre parle d'expression. Tu prends la parole plus facilement, et on remarque ce que tu gardais pour toi.",
  },
  changement: {
    1: "C'est le mois où ton chiffre parle de départ. Tu peux faire un premier pas sans avoir tout le plan.",
    5: "C'est le mois où ton chiffre parle de mouvement. Ce qui te semblait figé paraît plus facile à bouger, et une vieille envie peut devenir un projet daté.",
    9: "C'est le mois où ton chiffre parle de tri. Avant de changer, tu vois plus clairement ce que tu ne veux plus porter.",
  },
};

const EN_AMOUR: Record<Situation, string> = {
  celibataire: "Côté cœur, garde de la place dans ton agenda ce mois-là. Dis oui au dîner où tu ne connais presque personne.",
  couple: "À deux, c'est le bon moment pour parler de la suite, un soir où personne n'est pressé.",
  complique: "Quand c'est compliqué, ce mois sert à y voir clair : regarde ce que l'autre fait, pas seulement ce que l'autre écrit.",
};

export function lectureMoisCle(dateNaissance: string, envie: Envie, situation?: Situation): string[] {
  const m = moisCleCalcule(dateNaissance, envie);
  return [
    LECTURES[envie][m.moisPersonnel],
    ...(envie === "amour" && situation ? [EN_AMOUR[situation]] : []),
    ...(m.anniversaire ? ["C'est aussi le mois de ton anniversaire, donc l'un des plus intenses de ton année."] : []),
  ];
}

// Ce que le rapport apporte, écrit selon ce que la personne a répondu. Tout doit exister dans le rapport.
export function promesses(envie: Envie, situation: Situation | undefined, mois: string): string[] {
  const amour = {
    celibataire: "L'amour en 2027 quand on est célibataire",
    couple: "Ton couple en 2027",
    complique: "Ce que 2027 peut éclaircir dans ton histoire",
  };
  return [
    `Quoi faire en ${mois}, quoi préparer d'ici là et quoi garder ensuite`,
    `Le jour à retenir dans ton ${ENVIES[envie].moisDe}, et tes 4 autres dates clés`,
    situation ? amour[situation] : "L'amour en 2027",
    "Tes 12 mois, avec un conseil concret chaque mois",
    "L'argent, le travail et ton énergie",
  ];
}
