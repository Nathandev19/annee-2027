// Lecture gratuite du mois clé, montrée avant l'offre et reprise dans l'email. Écrite à l'avance : aucun appel à l'IA.
import { Approche, Attente, ATTENTES, ENVIES, Envie, moisCleCalcule, Situation } from "./astro";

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

// Ta façon d'aimer, par signe solaire : c'est là que la personne se reconnaît, juste avant l'offre.
export const FACON_D_AIMER: Record<string, string> = {
  Bélier: "Tu aimes vite et tu le montres. Si l'autre met trois jours à répondre, tu as déjà tourné la page, ou presque.",
  Taureau: "Tu aimes lentement, puis pour de bon. Tu regardes si l'autre tient parole avant de lui faire de la place.",
  Gémeaux: "Tu tombes d'abord pour une conversation. Le jour où vous n'avez plus rien à vous dire, ton cœur décroche.",
  Cancer: "Tu retiens tout ce que l'autre aime. Et tu attends en silence qu'on fasse pareil pour toi.",
  Lion: "Tu donnes beaucoup et tu veux que ça se voie. Un « merci » oublié te blesse plus que tu ne le dis.",
  Vierge: "Tu aimes en rendant service. Tu dis rarement « tu me manques », mais tu penses au rendez-vous de l'autre avant lui.",
  Balance: "Tu cherches la bonne entente. Tu dis « comme tu veux », puis tu regrettes de ne pas avoir dit ce que tu voulais.",
  Scorpion: "Tu aimes à fond ou pas du tout. Tu remarques le moindre changement de ton, et tu ne dis pas toujours que tu l'as vu.",
  Sagittaire: "Tu aimes quand ça reste léger et vrai. Dès qu'on te demande des comptes, tu regardes la porte.",
  Capricorne: "Tu caches tes sentiments derrière un emploi du temps chargé. Mais quand tu fais de la place à quelqu'un, c'est du sérieux.",
  Verseau: "Tu as besoin d'aimer sans te sentir à l'étroit. Tu prends de la distance pile quand l'autre commence à compter.",
  Poissons: "Tu devines ce que l'autre ressent avant qu'il en parle. Le piège, c'est d'aimer l'histoire que tu imagines plus que celle que tu vis.",
};

// Reprend la dernière réponse du quiz : la personne voit que ses réponses ont servi.
const SELON_APPROCHE: Record<Approche, string> = {
  ecrire: "Tu écris en premier, et c'est une force. Ce mois-là, envoie ton message, puis laisse à l'autre la place de répondre.",
  attendre: "Tu attends un signe de l'autre. Ce mois-là, donne-en un toi aussi : une question simple suffit.",
  semblant: "Tu fais semblant de rien, et l'autre ne devine pas. Ce mois-là, dis une seule chose vraie, même petite.",
  observer: "Tu observes longtemps avant de bouger. Ce mois-là, fixe-toi une limite : après deux bonnes conversations, propose un café.",
  mots: "Tu dis facilement que tu aimes. Ce mois-là, ajoute un geste que l'autre n'attend pas.",
  service: "Tu aimes en rendant service. Ce mois-là, dis aussi pourquoi tu le fais, l'autre ne le voit pas toujours.",
  moments: "Tu aimes les moments à deux. Ce mois-là, bloque une soirée et laissez vos téléphones dans une autre pièce.",
  gestes: "Tu montres les choses par des gestes. Ce mois-là, mets aussi des mots dessus, un soir où personne n'est pressé.",
};

export function lectureMoisCle(dateNaissance: string, envie: Envie, situation?: Situation, approche?: Approche): string[] {
  const m = moisCleCalcule(dateNaissance, envie);
  return [
    LECTURES[envie][m.moisPersonnel],
    ...(envie === "amour" && approche ? [SELON_APPROCHE[approche]] : envie === "amour" && situation ? [EN_AMOUR[situation]] : []),
    ...(m.anniversaire ? ["C'est aussi le mois de ton anniversaire, donc l'un des plus intenses de ton année."] : []),
  ];
}

// Un passage du rapport d'exemple (Léa, fictive) : on montre ce que contient la partie vendue, sans rien inventer.
export const EXTRAIT_DATE: Record<"amour" | "argent", string> = {
  amour: "Le 14 mai, prends l'initiative : propose un café ou une balade à la personne avec qui tu as envie de prolonger une conversation.",
  argent: "Le 7 février, montre un premier aperçu à une personne dont tu apprécies les retours.",
};

// Ce que le rapport apporte, écrit selon ce que la personne a répondu. Tout doit exister dans le rapport.
export function promesses(envie: Envie, situation: Situation | undefined, mois: string, attente?: Attente): string[] {
  const amour = {
    celibataire: "L'amour en 2027 quand on est célibataire",
    couple: "Ton couple en 2027",
    complique: "Ce que 2027 peut éclaircir dans ton histoire",
  };
  return [
    `Quoi faire en ${mois}, quoi préparer d'ici là et quoi garder ensuite`,
    `Le jour à retenir dans ton ${ENVIES[envie].moisDe}, et tes 4 autres dates clés`,
    attente ? ATTENTES[attente].promesse : situation ? amour[situation] : "L'amour en 2027",
    "Tes 12 mois, avec un conseil concret chaque mois",
    "L'argent, le travail et ton énergie",
  ];
}
