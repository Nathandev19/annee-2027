import { bufferBranche } from "@/lib/buffer";
import { db } from "@/lib/clients";
import { ajouterJours, ecartJours, jourParis } from "@/lib/dates";
import { PROJETS, projetDuCanal } from "@/lib/projets";
import { titreVideo } from "@/lib/titres";

export const NB_JOURS = 90;

export type Jour = { vues: number; sorties: number; visiteurs: number; ventes: number; ca: number }; // vues : gagnées ce jour-là ; sorties : vues à ce jour des vidéos publiées ce jour-là ; ca en centimes
export type Video = { id: string; projet: string | null; reseau: string; titre: string; date: string; jour: string; vignette: string | null; film: string | null; lien: string | null; vues: number; releve: string | null }; // releve : jour de ses derniers chiffres
export type VuesJour = Pick<Jour, "vues" | "sorties">;
export type Fait = { projet: string; vente: boolean; texte: string; quand: string };
export type Donnees = {
  jours: string[]; // du plus ancien à aujourd'hui
  series: Record<string, Jour[]>;
  parReseau: Record<string, Record<string, VuesJour[]>>; // projet, puis réseau : la part de chacun dans les vues de series
  videos: Video[];
  avenir: Video[];
  fil: Fait[];
  buffer: "absent" | "attente" | "erreur" | "ok";
  dernierReleve: string | null; // jour des derniers chiffres de Buffer
  debutVues: string | null; // premier jour où l'on connaît les vues gagnées
  parSortie: boolean; // pas encore une semaine de relevés : on montre les vues selon le jour de sortie
};

type Releve = { publication_id: string; jour: string; vues: number };
type Publication = { id: string; canal: string; reseau: string; texte: string; vignette: string | null; lien: string | null; statut: string; date: string; maj_le: string };
type Evenement = { visiteur: string; etape: string; montant: number | null; cree_le: string };

// Supabase renvoie 1000 lignes au plus par appel.
async function toutLire<T>(table: string, colonnes: string, ordre: string[], depuis?: [string, string]): Promise<T[]> {
  const base = db();
  const lignes: T[] = [];
  for (let page = 0; page < 100; page++) {
    let q = base.from(table).select(colonnes).range(page * 1000, page * 1000 + 999);
    for (const o of ordre) q = q.order(o, { ascending: true });
    if (depuis) q = q.gte(depuis[0], depuis[1]);
    const { data, error } = await q;
    if (error) throw new Error(error.message);
    lignes.push(...(data as T[]));
    if (data.length < 1000) break;
  }
  return lignes;
}

// Buffer donne des compteurs cumulés. Les vues d'un jour sont l'écart avec le relevé d'avant, réparti
// sur les jours sans relevé. Pour une vidéo déjà ancienne au premier relevé, on ignore le cumul de départ :
// on ne sait pas quels jours il a été fait. Même chose pour tout ce que contient le premier relevé du compte.
export function vuesGagnees(releves: Releve[], publieLe: string, premierDuCompte: string): Map<string, number> {
  const gains = new Map<string, number>();
  const tries = [...releves].sort((a, b) => a.jour.localeCompare(b.jour));
  tries.forEach((r, i) => {
    if (!i) {
      if (r.jour > premierDuCompte && ecartJours(publieLe, r.jour) <= 1) gains.set(r.jour, r.vues);
      return;
    }
    const avant = tries[i - 1];
    const n = ecartJours(avant.jour, r.jour);
    const gain = Math.max(0, r.vues - avant.vues);
    for (let j = 1; j <= n; j++) {
      gains.set(ajouterJours(avant.jour, j), Math.floor((gain * j) / n) - Math.floor((gain * (j - 1)) / n));
    }
  });
  return gains;
}

// Buffer prend la toute première image comme couverture : un fond vide sur nos vidéos animées. Son adresse
// contient celle du fichier vidéo, dont on montre alors une image un peu plus loin.
function filmDe(vignette: string | null): string | null {
  if (!vignette?.startsWith("https://images.buffer.com/")) return null;
  const film = new URL(vignette).searchParams.get("url");
  return film?.startsWith("https://buffer-media-uploads.s3.amazonaws.com/") ? film : null;
}

export async function chargerTableau(): Promise<Donnees> {
  const aujourdhui = jourParis(new Date());
  const debut = ajouterJours(aujourdhui, 1 - NB_JOURS);
  const jours = Array.from({ length: NB_JOURS }, (_, i) => ajouterJours(debut, i));
  const rang = new Map(jours.map((j, i) => [j, i]));
  const vide = (): Jour[] => jours.map(() => ({ vues: 0, sorties: 0, visiteurs: 0, ventes: 0, ca: 0 }));
  const series: Record<string, Jour[]> = Object.fromEntries(PROJETS.map((p) => [p.cle, vide()]));

  // Un jour de marge : minuit à Paris tombe la veille en UTC.
  const evenements = await toutLire<Evenement>("evenements", "visiteur,etape,montant,cree_le", ["cree_le", "id"], ["cree_le", `${ajouterJours(debut, -1)}T00:00:00Z`]);
  const site = PROJETS.find((p) => p.site)!.cle;
  const vus = new Set<string>();
  const fil: Fait[] = [];
  const recent = new Date(Date.now() - 2 * 86400000).toISOString();
  for (const e of evenements) {
    const jour = jourParis(new Date(e.cree_le));
    const c = series[site][rang.get(jour) ?? -1];
    if (!c) continue;
    if (e.etape === "achat") {
      c.ventes++;
      c.ca += e.montant ?? 0;
    } else if (!vus.has(`${jour} ${e.visiteur}`)) {
      vus.add(`${jour} ${e.visiteur}`);
      c.visiteurs++;
    }
    if (e.cree_le < recent) continue;
    if (e.etape === "achat") fil.push({ projet: site, vente: true, texte: `Nouvelle vente, ${((e.montant ?? 0) / 100).toFixed(2).replace(".", ",")} €`, quand: e.cree_le });
    if (e.etape === "cadeau") fil.push({ projet: site, vente: false, texte: "Un email laissé pour l'aperçu gratuit", quand: e.cree_le });
    if (e.etape === "paiement") fil.push({ projet: site, vente: false, texte: "Quelqu'un a cliqué sur payer", quand: e.cree_le });
  }

  const d: Donnees = { jours, series, parReseau: Object.fromEntries(PROJETS.map((p) => [p.cle, {}])), videos: [], avenir: [], fil, buffer: bufferBranche() ? "attente" : "absent", dernierReleve: null, debutVues: null, parSortie: true };
  try {
    const [publications, releves, { data: lectures, error }] = await Promise.all([
      toutLire<Publication>("publications", "id,canal,reseau,texte,vignette,lien,statut,date,maj_le", ["id"]),
      toutLire<Releve>("releves", "publication_id,jour,vues", ["jour", "publication_id"]),
      db().from("lectures").select("ok,cree_le").order("cree_le", { ascending: false }).limit(1),
    ]);
    if (error) throw new Error(error.message);
    if (d.buffer !== "absent" && lectures.length) d.buffer = lectures[0].ok === false ? "erreur" : "ok";
    const parPublication = new Map<string, Releve[]>();
    for (const r of releves) parPublication.set(r.publication_id, [...(parPublication.get(r.publication_id) ?? []), r]);
    // Buffer rafraîchit les comptes à des heures différentes : un jour où seuls quelques posts sont relus ne compte pas.
    const parJour = new Map<string, number>();
    for (const r of releves) parJour.set(r.jour, (parJour.get(r.jour) ?? 0) + 1);
    const recents = [...parJour].slice(-7);
    const plein = Math.max(...recents.map(([, n]) => n)) / 2;
    d.dernierReleve = recents.findLast(([, n]) => n >= plein)?.[0] ?? null;
    d.parSortie = !d.dernierReleve || ecartJours(releves[0].jour, d.dernierReleve) < 7;
    const canal = new Map(publications.map((p) => [p.id, p.canal]));
    const premier = new Map<string, string>();
    for (const r of releves) {
      const c = canal.get(r.publication_id) ?? "";
      if (!premier.has(c)) premier.set(c, r.jour); // relevés lus du plus ancien au plus récent
    }
    // Une publication programmée puis supprimée dans Buffer reste dans la table avec une vieille date de lecture.
    const derniereLecture = publications.reduce((m, p) => (p.maj_le > m ? p.maj_le : m), "");
    for (const p of publications) {
      const projet = projetDuCanal(p.canal)?.cle ?? null;
      const jour = jourParis(new Date(p.date));
      const siens = parPublication.get(p.id) ?? [];
      const v: Video = { id: p.id, projet, reseau: p.reseau, titre: titreVideo(p.texte), date: p.date, jour, vignette: p.vignette, film: filmDe(p.vignette), lien: p.lien, vues: Math.max(0, ...siens.map((r) => r.vues)), releve: siens.at(-1)?.jour ?? null };
      if (p.statut === "scheduled") {
        if (p.maj_le === derniereLecture && Date.parse(p.date) > Date.now()) d.avenir.push(v);
        continue;
      }
      // Photo de profil ou de couverture, pas une vidéo. Facebook lui compte quand même des affichages.
      if (!p.texte && !v.film && (p.reseau === "facebook" || !v.vues)) continue;
      d.videos.push(v);
      if (projet && p.date >= recent) fil.push({ projet, vente: false, texte: `Vidéo publiée : ${v.titre}`, quand: p.date });
      if (!projet) continue;
      const reseau = (d.parReseau[projet][p.reseau] ??= jours.map(() => ({ vues: 0, sorties: 0 })));
      const sortie = rang.get(jour);
      if (sortie !== undefined) for (const s of [series[projet], reseau]) s[sortie].sorties += v.vues;
      for (const [j, n] of vuesGagnees(siens, jour, premier.get(p.canal) ?? "")) {
        if (!d.debutVues || j < d.debutVues) d.debutVues = j;
        const i = rang.get(j);
        if (i !== undefined) for (const s of [series[projet], reseau]) s[i].vues += n;
      }
    }
  } catch (e) {
    // Sans les tables du tableau, on montre quand même les visiteurs et les ventes.
    console.error("Tableau : publications illisibles", e);
    d.buffer = d.buffer === "absent" ? "absent" : "erreur";
  }
  d.videos.sort((a, b) => b.vues - a.vues);
  d.avenir.sort((a, b) => a.date.localeCompare(b.date));
  d.fil.sort((a, b) => b.quand.localeCompare(a.quand));
  // La même vidéo sortie sur trois réseaux ne fait qu'une ligne.
  d.fil = d.fil.filter((f, i) => f.vente || !f.texte.startsWith("Vidéo publiée") || d.fil.findIndex((g) => g.projet === f.projet && g.texte === f.texte) === i).slice(0, 40);
  return d;
}
