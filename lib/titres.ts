// La légende d'un classement ne dit pas son sujet (« Tu es dans le top 3 ? Et le Taureau… ») : il n'est écrit
// que dans l'image. On reconnaît ces vidéos à leur légende. Inutile d'en ajouter si la légende dit déjà le sujet.
const CLASSEMENTS: [RegExp, string][] = [
  [/^Tu es dans le top 3 \? Et le Verseau/, "Les 3 signes que 2027 va secouer"],
  [/^Tu es dans le top 3 \? Et la Balance.*#ex\b/s, "Les 3 signes dont l'ex va revenir en 2027"],
  [/^Tu es dans le top 3 \? Et le Taureau.*#mariage/s, "Les 3 signes qui vont se marier en 2027"],
  [/^Tu es dans le top 3 \? Et le Taureau/, "Les 3 signes qui vont rencontrer le bon en 2027"],
  [/^Tu es dans le top 3 \? Et les Poissons/, "Les 3 signes aimés en secret en 2027"],
  [/^Tu penses à qui, là \? Et le Cancer/, "Les 3 signes qui vont craquer pour un ami en 2027"],
  [/^Tu es dans le top 3 \? Et le Scorpion/, "Les 3 signes que tout le monde va vouloir en 2027"],
  [/^Tu es dans le top 3 \? Et le Lion/, "Les 3 signes qui vont finir 2027 en couple"],
  [/^Tu es dans le top 3 \? Et le Capricorne/, "Les 3 signes qui vont tout quitter en 2027"],
];

// Les épisodes de Brumeville ont un titre que la légende ne donne pas : elle commence par l'accroche.
const EPISODES: [RegExp, string][] = [
  [/^Dans ma ville, chaque enfant porte une lanterne/, "La lanterne de Malo"],
  [/^Dans ma ville, quand tu es amoureux, ta lanterne devient rose/, "La lanterne rose"],
  [/^Dans ma ville, quand tu dois un pardon à quelqu'un, un caillou/, "Le caillou"],
  [/^Si tu fais attendre quelqu'un ici, tu te figes/, "Cent douze jours"],
];

export function titreVideo(texte: string): string {
  const connu = [...CLASSEMENTS, ...EPISODES].find(([legende]) => legende.test(texte.trim()))?.[1];
  if (connu) return connu;
  const t = texte.replace(/#\S+/g, "").replace(/\p{Extended_Pictographic}|\uFE0F|\u200D/gu, "").replace(/\s+/g, " ").trim();
  return t.length > 60 ? `${t.slice(0, 57).trimEnd()}…` : t || "Sans texte";
}
