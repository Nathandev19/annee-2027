// Lien des emails qui rouvre directement l'offre, sans refaire le quiz.
// Les réponses voyagent après le « # » : cette partie de l'adresse n'est jamais envoyée à un serveur.
import { APPROCHES, Approche, ATTENTES, Attente, ENVIES, Envie, profilDepuis, SITUATIONS, Situation } from "./astro";

export type Reponses = { prenom: string; date: string; envie?: Envie; situation?: Situation; attente?: Attente; approche?: Approche; relance?: string };
const CLE = "#offre=";
export const RELANCE_OK = /^[\w-]{8,64}$/;

export function ancreOffre(r: Reponses): string {
  return CLE + Buffer.from(JSON.stringify([r.prenom, r.date, r.envie ?? "", r.situation ?? "", r.relance ?? "", r.attente ?? "", r.approche ?? ""])).toString("base64url");
}

// Côté navigateur. Un lien abîmé ou trafiqué donne null, et l'accueil s'affiche normalement.
export function lireAncre(ancre: string): Reponses | null {
  if (!ancre.startsWith(CLE)) return null;
  try {
    const octets = Uint8Array.from(atob(ancre.slice(CLE.length).replace(/-/g, "+").replace(/_/g, "/")), (c) => c.charCodeAt(0));
    const [p, date, envie, situation, relance, attente, approche] = (JSON.parse(new TextDecoder().decode(octets)) as unknown[]).map(String);
    const prenom = p.trim().slice(0, 40);
    if (!prenom) return null;
    profilDepuis(prenom, date); // refuse une date impossible
    return {
      prenom,
      date,
      envie: Object.hasOwn(ENVIES, envie) ? (envie as Envie) : undefined,
      situation: Object.hasOwn(SITUATIONS, situation) ? (situation as Situation) : undefined,
      attente: Object.hasOwn(ATTENTES, attente) ? (attente as Attente) : undefined,
      approche: Object.hasOwn(APPROCHES, approche) ? (approche as Approche) : undefined,
      relance: RELANCE_OK.test(relance) ? relance : undefined,
    };
  } catch {
    return null;
  }
}
