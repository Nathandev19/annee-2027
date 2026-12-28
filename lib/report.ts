import Anthropic from "@anthropic-ai/sdk";
import OpenAI from "openai";
import { zodTextFormat } from "openai/helpers/zod";
import { z } from "zod";
import { zodOutputFormat } from "@anthropic-ai/sdk/helpers/zod";
import { APPROCHES, Approche, ATTENTES, Attente, datesCles, ENVIES, Envie, Profil, SENS_ANNEE, SITUATIONS, Situation, moisCle, moisDe2027, QUESTIONS_AMOUR } from "./astro";

export type Contexte = { envie?: Envie; situation?: Situation; attente?: Attente; approche?: Approche };

export const MOIS = [
  "Janvier", "Février", "Mars", "Avril", "Mai", "Juin",
  "Juillet", "Août", "Septembre", "Octobre", "Novembre", "Décembre",
] as const;

export const RapportSchema = z.object({
  titre: z.string().describe("Le titre de l'année de la personne, 3 à 8 mots, marquant"),
  accroche: z.string().describe("Une phrase forte qui résume son année"),
  introduction: z.string().describe("2 paragraphes, 120 à 160 mots, séparés par une ligne vide"),
  anneePersonnelle: z.string().describe("Ce que son année personnelle signifie pour elle, 90 à 120 mots"),
  mois: z
    .array(
      z.object({
        mois: z.string(),
        energie: z.number().int().min(1).max(5),
        titre: z.string().describe("3 à 6 mots"),
        texte: z.string().describe("60 à 90 mots"),
        conseil: z.string().describe("Une action concrète, 1 phrase"),
      }),
    )
    .describe("Exactement 12 entrées, de Janvier à Décembre 2027"),
  moisCle: z
    .object({
      titre: z.string().describe("3 à 7 mots"),
      avant: z.string().describe("Ce que la personne prépare d'ici là, 50 à 70 mots"),
      pendant: z.string().describe("Ce qu'elle fait pendant ce mois, avec la date à retenir, 90 à 120 mots"),
      apres: z.string().describe("Ce qu'elle garde ensuite, 40 à 60 mots"),
    })
    .describe("La partie la plus attendue du rapport : le mois clé de la personne"),
  amour: z.string().describe("120 à 160 mots"),
  argent: z.string().describe("Argent et travail, 120 à 160 mots"),
  energie: z.string().describe("Énergie et bien-être, 100 à 140 mots"),
  datesCles: z
    .array(z.object({ date: z.string().describe("ex. 21 mars"), pourquoi: z.string() }))
    .describe("Exactement 5 dates clés de 2027"),
  aLacher: z.array(z.string()).describe("3 choses à laisser derrière toi en 2027"),
  aOser: z.array(z.string()).describe("3 choses à oser en 2027"),
  motDeLAnnee: z.string().describe("Un seul mot"),
  messageFinal: z.string().describe("Lettre de fin, 80 à 110 mots, sans signature"),
});

type Ecrit = z.infer<typeof RapportSchema>;
// moisCle manque dans les rapports vendus avant son ajout : ils doivent rester lisibles.
export type Rapport = Omit<Ecrit, "moisCle"> & { moisCle?: Ecrit["moisCle"] & { nom: string; mois: string; date: string } };

const SYSTEM = `Tu écris des rapports d'horoscope annuel personnalisés en français, vendus comme divertissement.

Style :
- Tu tutoies la personne et utilises son prénom de temps en temps, sans excès.
- Ton chaleureux, moderne, un peu complice, comme une amie qui connaît l'astrologie. Pas de jargon lourd.
- Sois concret : des situations de vie réelles (travail, ami·es, couple, argent, projets, fatigue), des conseils actionnables.
- Le niveau d'énergie et le thème de chaque mois te sont fournis : respecte-les exactement et écris chaque mois en accord avec eux (un mois à 2 est calme ou exigeant, un mois à 5 est un sommet).
- Ne cite jamais les calculs dans le texte : pas de « mois personnel 8 », pas de note d'énergie comme « 5/5 », pas de nom de thème entre parenthèses.
- Tu ne connais ni le genre de la personne, ni celui de la personne qu'elle aime. Tourne tes phrases pour éviter les accords (« tu as senti » plutôt que « tu t'es sentie »). Si c'est impossible, utilise le point médian (« toi seul·e »). Vérifie aussi le titre et l'accroche.
- Les dates précises te sont fournies. Ne cite aucun autre jour du mois, nulle part.
- Chaque rapport doit sembler écrit pour cette personne : relie tes interprétations à son signe, son élément, sa planète, son chemin de vie et son année personnelle.

Règles strictes :
- Jamais de prédiction de maladie, d'accident, de décès, de rupture certaine ou de catastrophe. Les passages difficiles sont présentés comme des défis à traverser, avec une piste.
- Aucun conseil médical, juridique ou d'investissement. Pas de chiffres d'argent promis.
- Ne pousse jamais à acheter quoi que ce soit.
- Pas d'emoji. Pas de markdown.

Écriture humaine (très important) :
- Phrases simples et précises, comme une vraie rédactrice de magazine. Une idée par phrase.
- Interdit : « voyage », « univers », « énergie cosmique », « alignement », « vibrations », « magie », « transformation profonde », « embrasser », « déployer tes ailes », « Et si… ».
- Pas d'énumérations par trois systématiques, pas de tiret cadratin, pas de question rhétorique en ouverture.
- Préfère les exemples concrets (un message à envoyer, un rendez-vous à poser, un dossier à finir) aux formules abstraites.`;

// Sans envie connue (lien ancien, champ vide), on suit la promesse du site : le mois de l'amour.
const envieDe = (c: Contexte): Envie => c.envie ?? "amour";

function consigne(p: Profil, c: Contexte = {}): string {
  const envie = envieDe(c);
  const cle = moisCle(p.dateNaissance, envie);
  const dates = datesCles(p.dateNaissance, envie);
  const raisons = { cle: `la date à retenir de son ${ENVIES[envie].moisDe}`, anniversaire: "son anniversaire", mois: "un temps fort de ce mois" };
  return `Écris le rapport "Ton année 2027" pour cette personne.

Prénom : ${p.prenom}
Date de naissance : ${p.dateNaissance}
Signe solaire : ${p.signe.nom} (élément ${p.signe.element}, planète maîtresse ${p.signe.planete})
Chemin de vie : ${p.cheminDeVie}
Année personnelle 2027 : ${p.anneePersonnelle} (${SENS_ANNEE[p.anneePersonnelle]})

Mois de 2027 (énergie sur 5 et thème numérologique, à respecter) :
${moisDe2027(p.dateNaissance)
  .map((m, i) => `- ${MOIS[i]} : énergie ${m.energie}/5, mois personnel ${m.moisPersonnel} (${m.theme})${m.anniversaire ? ", mois de son anniversaire" : ""}`)
  .join("\n")}

Son ${ENVIES[envie].moisDe} est ${cle}. C'est la promesse principale du rapport : quand tu parles de ${cle}, on doit comprendre que c'est ce mois-là, avec quelque chose de précis à faire. Dans les textes des autres mois, n'en parle pas. Ne cite chaque date clé qu'une fois par partie.
Dates clés de 2027, déjà calculées :
${dates.map((d) => `- ${d.date} : ${raisons[d.raison]}`).join("\n")}

${c.envie ? `Ce que cette personne veut le plus en 2027 : ${ENVIES[c.envie].mots}. Donne à ce thème une place centrale (introduction, mois clés, dates clés).` : ""}
${c.situation ? `Situation amoureuse : ${SITUATIONS[c.situation].toLowerCase()}. Adapte la partie Amour à cette situation.` : ""}
${c.attente ? `En amour, elle attend surtout ceci de 2027 : ${ATTENTES[c.attente].mots}. La partie Amour et le mois clé y répondent directement, avec une façon concrète de s'y prendre. Ne promets jamais ce que l'autre personne va ressentir ou faire, et rappelle de respecter son choix si elle ne suit pas.` : ""}
${c.approche && c.situation ? `${QUESTIONS_AMOUR[c.situation].approche.debut} ${APPROCHES[c.approche].mots}. Pars de cette habitude dans la partie Amour, sans la juger, et propose un petit pas de côté.` : ""}

Respecte les longueurs indiquées dans le schéma.`;
}

// La génération est découpée en 4 parties écrites en parallèle : le rapport arrive environ 4 fois plus vite.
const MoisSchema = RapportSchema.shape.mois.element;
const PARTIES = [
  {
    nom: "ouverture",
    schema: RapportSchema.pick({ titre: true, accroche: true, introduction: true, anneePersonnelle: true, motDeLAnnee: true, datesCles: true, messageFinal: true }),
    consigne: "Écris seulement ces parties du rapport : titre, accroche, introduction, année personnelle, mot de l'année, 5 dates clés et lettre de fin. Dans les dates clés, reprends les 5 dates fournies, dans le même ordre.",
  },
  {
    nom: "mois_1_6",
    schema: z.object({ mois: z.array(MoisSchema).describe("Exactement 6 entrées, de Janvier à Juin 2027") }),
    consigne: "Écris seulement les mois de Janvier à Juin 2027 (6 entrées).",
  },
  {
    nom: "mois_7_12",
    schema: z.object({ mois: z.array(MoisSchema).describe("Exactement 6 entrées, de Juillet à Décembre 2027") }),
    consigne: "Écris seulement les mois de Juillet à Décembre 2027 (6 entrées).",
  },
  {
    nom: "themes",
    schema: RapportSchema.pick({ moisCle: true, amour: true, argent: true, energie: true, aLacher: true, aOser: true }),
    consigne: "Écris seulement ces parties du rapport : le mois clé, amour, argent et travail, énergie, 3 choses à lâcher et 3 choses à oser.",
  },
] as const;

// Fournisseur choisi par les variables d'environnement :
// OPENAI_API_KEY présente -> OpenAI, sinon Claude (ANTHROPIC_API_KEY).
// onPartie est appelé à chaque partie terminée (pour afficher l'avancement).
export async function genererRapport(p: Profil, c: Contexte = {}, onPartie?: (faites: number) => void): Promise<Rapport> {
  const appel = process.env.OPENAI_API_KEY ? viaOpenAI : viaClaude;
  let faites = 0;
  const resultats = await Promise.all(
    PARTIES.map(async (partie) => {
      const r = await appel(partie.schema, partie.nom, `${consigne(p, c)}\n\n${partie.consigne}`);
      faites += 1;
      onPartie?.(faites);
      return r as Record<string, unknown>;
    }),
  );
  const [ouverture, debut, fin, themes] = resultats as [Record<string, unknown>, { mois: Rapport["mois"] }, { mois: Rapport["mois"] }, Record<string, unknown>];
  const rapport = { ...ouverture, ...themes, mois: [...debut.mois.slice(0, 6), ...fin.mois.slice(0, 6)] } as Rapport;
  if (rapport.mois.length !== 12) throw new Error("Rapport incomplet : il faut 12 mois");
  // La courbe affichée doit être exactement celle de l'aperçu gratuit.
  const calcul = moisDe2027(p.dateNaissance);
  rapport.mois = rapport.mois.map((m, i) => ({ ...m, mois: MOIS[i], energie: calcul[i].energie }));
  // Le mois et les dates affichés viennent du calcul, jamais de l'IA.
  const envie = envieDe(c);
  const dates = datesCles(p.dateNaissance, envie);
  if (rapport.datesCles.length < 5) throw new Error("Rapport incomplet : il faut 5 dates clés");
  rapport.datesCles = dates.map((d, i) => ({ ...rapport.datesCles[i], date: d.date }));
  rapport.moisCle = { ...rapport.moisCle!, nom: ENVIES[envie].moisDe, mois: moisCle(p.dateNaissance, envie), date: dates.find((d) => d.raison === "cle")!.date };
  return rapport;
}

async function viaOpenAI(schema: z.ZodType, nom: string, input: string): Promise<unknown> {
  const client = new OpenAI();
  const base = {
    model: process.env.OPENAI_MODEL ?? "gpt-6.2-sol",
    instructions: SYSTEM,
    input,
    text: { format: zodTextFormat(schema as z.ZodObject, nom) },
  };
  // Réflexion courte : c'est elle qui faisait attendre plus d'une minute avant le premier mot.
  const effort = process.env.OPENAI_EFFORT ?? "low";
  let reponse;
  try {
    reponse = await client.responses.parse({ ...base, reasoning: { effort } } as Parameters<typeof client.responses.parse>[0]);
  } catch (e) {
    if (!/reasoning|effort/i.test(String(e))) throw e;
    reponse = await client.responses.parse(base as Parameters<typeof client.responses.parse>[0]);
  }
  if (!reponse.output_parsed) throw new Error(`Rapport vide (${nom}, statut=${reponse.status})`);
  return reponse.output_parsed;
}

async function viaClaude(schema: z.ZodType, nom: string, input: string): Promise<unknown> {
  const client = new Anthropic();
  // Si le modèle principal refuse, l'API relance automatiquement sur un modèle de secours.
  const reponse = await client.beta.messages.parse({
    model: "claude-opus-5-5",
    betas: ["server-side-fallback-2026-07-01"],
    fallbacks: "default",
    max_tokens: 8000,
    output_config: { effort: "low", format: zodOutputFormat(schema as z.ZodObject) },
    system: SYSTEM,
    messages: [{ role: "user", content: input }],
  });
  if (reponse.stop_reason === "refusal") throw new Error(`Génération refusée (${nom})`);
  if (!reponse.parsed_output) throw new Error(`Rapport vide (${nom}, stop_reason=${reponse.stop_reason})`);
  return reponse.parsed_output;
}
