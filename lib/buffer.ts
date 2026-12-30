import { db } from "@/lib/clients";
import { jourParis } from "@/lib/dates";

// Lecture seule de Buffer. Il ne rafraîchit ses chiffres qu'une fois par jour et cesse de suivre un post
// après 30 jours : on recopie donc ses compteurs dans notre base à chaque lecture.
const ADRESSE = () => process.env.BUFFER_API_URL ?? "https://api.buffer.com";
// Un compte Buffer gratuit s'arrête à 3 réseaux : chaque projet a donc son propre compte, et sa propre clé.
const cles = () =>
  [process.env.BUFFER_API_KEY, process.env.BUFFER_API_KEY_BRUMEVILLE, process.env.BUFFER_API_KEY_NEGOSCORE, process.env.BUFFER_API_KEY_SNIPER].filter((c): c is string => !!c);
export const bufferBranche = () => cles().length > 0;

type Post = {
  id: string;
  text: string | null;
  dueAt: string | null;
  sentAt: string | null;
  channelId: string;
  channelService: string;
  assets: { thumbnail: string | null; source: string | null }[];
  metrics: { type: string; value: number }[] | null;
  metricsUpdatedAt: string | null;
};

// Pour une vidéo envoyée par Buffer, la source est le fichier : seule une page publique sert de lien.
const PAGE_PUBLIQUE = /^https:\/\/(www\.tiktok\.com|(www\.)?youtube\.com|youtu\.be)\//;

async function demander<T>(cle: string, query: string, variables: Record<string, unknown> = {}): Promise<T> {
  const r = await fetch(ADRESSE(), {
    method: "POST",
    headers: { "content-type": "application/json", authorization: `Bearer ${cle}` },
    body: JSON.stringify({ query, variables }),
    cache: "no-store",
    signal: AbortSignal.timeout(20000),
  });
  const corps = await r.json().catch(() => null);
  if (!r.ok || corps?.errors?.length) throw new Error(corps?.errors?.[0]?.message ?? `Buffer répond ${r.status}`);
  return corps.data as T;
}

async function posts(cle: string, organizationId: string, statut: "sent" | "scheduled"): Promise<Post[]> {
  const liste: Post[] = [];
  let after: string | null = null;
  for (let page = 0; page < 5; page++) {
    const d: { posts: { edges: { node: Post }[]; pageInfo: { hasNextPage: boolean; endCursor: string | null } } } = await demander(
      cle,
      `query Posts($after: String, $organizationId: OrganizationId!) {
        posts(first: 100, after: $after, input: {
          organizationId: $organizationId
          filter: { status: [${statut}] }
          sort: [{ field: dueAt, direction: ${statut === "sent" ? "desc" : "asc"} }]
        }) {
          edges { node {
            id text dueAt sentAt channelId channelService metricsUpdatedAt
            assets { thumbnail source }
            metrics { type value }
          } }
          pageInfo { hasNextPage endCursor }
        }
      }`,
      { after, organizationId },
    );
    liste.push(...d.posts.edges.map((e) => e.node));
    after = d.posts.pageInfo.endCursor;
    if (!d.posts.pageInfo.hasNextPage) break;
  }
  return liste;
}

type Lu = { publications: Record<string, unknown>[]; releves: Record<string, unknown>[] };

async function lireCompte(cle: string, maintenant: string, lu: Lu) {
  const { account } = await demander<{ account: { organizations: { id: string }[] } }>(cle, "{ account { organizations { id } } }");
  for (const { id } of account.organizations) {
    const { channels } = await demander<{ channels: { id: string; name: string }[] }>(
      cle,
      "query Canaux($organizationId: OrganizationId!) { channels(input: { organizationId: $organizationId }) { id name } }",
      { organizationId: id },
    );
    const noms = new Map(channels.map((c) => [c.id, c.name]));
    for (const statut of ["sent", "scheduled"] as const) {
      for (const p of await posts(cle, id, statut)) {
        const date = p.sentAt ?? p.dueAt;
        if (!date) continue;
        const media = p.assets[0];
        lu.publications.push({
          id: p.id,
          canal: noms.get(p.channelId) ?? p.channelId,
          reseau: p.channelService,
          texte: p.text ?? "",
          vignette: media?.thumbnail ?? null,
          lien: media?.source && PAGE_PUBLIQUE.test(media.source) ? media.source : null,
          statut,
          date,
          maj_le: maintenant,
        });
        if (!p.metrics?.length || !p.metricsUpdatedAt) continue;
        const m = Object.fromEntries(p.metrics.map((x) => [x.type, Math.round(x.value)]));
        lu.releves.push({
          publication_id: p.id,
          jour: jourParis(new Date(p.metricsUpdatedAt)),
          vues: m.views ?? m.impressions ?? 0, // Facebook ne donne que des affichages pour une image
          jaime: m.reactions ?? 0,
          commentaires: m.comments ?? 0,
          partages: m.shares ?? 0,
        });
      }
    }
  }
}

async function lireEtEnregistrer() {
  const maintenant = new Date().toISOString();
  const lu: Lu = { publications: [], releves: [] };
  // Un compte en panne ne doit pas faire perdre le relevé des autres : on enregistre ce qui a été lu, puis on signale.
  const pannes: unknown[] = [];
  for (const cle of cles()) await lireCompte(cle, maintenant, lu).catch((e) => pannes.push(e));
  const base = db();
  if (lu.publications.length) {
    const { error } = await base.from("publications").upsert(lu.publications, { onConflict: "id" });
    if (error) throw new Error(error.message);
  }
  if (lu.releves.length) {
    const { error } = await base.from("releves").upsert(lu.releves, { onConflict: "publication_id,jour" });
    if (error) throw new Error(error.message);
  }
  if (pannes.length) throw pannes[0];
}

// Lancée par la tâche du matin et par l'ouverture du tableau. Une lecture au plus toutes les 3 heures,
// réussie ou non : Buffer limite le nombre d'appels et ses chiffres ne bougent qu'une fois par jour.
// Répond vrai si une lecture a eu lieu.
export async function relever(): Promise<boolean> {
  if (!bufferBranche()) return false;
  const base = db();
  const { data: recentes, error } = await base
    .from("lectures")
    .select("id")
    .gte("cree_le", new Date(Date.now() - 3 * 3600000).toISOString())
    .limit(1);
  if (error || recentes.length) return false;
  const { data: lecture } = await base.from("lectures").insert({ ok: null, message: null }).select().single();
  if (!lecture) return false;
  try {
    await lireEtEnregistrer();
    await base.from("lectures").update({ ok: true }).eq("id", lecture.id);
  } catch (e) {
    console.error("Lecture de Buffer", e);
    await base.from("lectures").update({ ok: false, message: String(e).slice(0, 300) }).eq("id", lecture.id);
  }
  return true;
}
