import type { Metadata } from "next";
import Link from "next/link";
import { db } from "@/lib/clients";
import { estAdmin } from "@/lib/admin";
import { jourParis, TZ } from "@/lib/dates";
import { deconnexion } from "./actions";
import { Contenu, Exclure } from "./Client";
import { Connexion } from "./Connexion";
import "./admin.css";

export const metadata: Metadata = { title: "Admin · Ton année 2027", robots: { index: false, follow: false } };
export const dynamic = "force-dynamic";

// Chaque étape est comptée quand son écran s'affiche : qui part devant une question manque à la ligne suivante.
const TUNNEL: [string, string][] = [
  ["accueil", "Arrivée sur le site"],
  ["portrait", "Lit le portrait de son signe"],
  ["date", "Commence le quiz (voit la date)"],
  ["coeur", "A donné sa date"],
  ["attente", "Ce qu'elle attend de l'amour"],
  ["approche", "Sa façon de faire"],
  ["prenom_fin", "Voit la question du prénom"],
  ["apercu", "Voit l'aperçu gratuit"],
  ["offre", "Voit le début de l'offre"],
  ["prix", "Voit le prix et le bouton"],
  ["bouton", "Touche le bouton d'achat"],
  ["paiement", "Part vers le paiement"],
  ["achat", "Achète"],
];
const PERIODES: Record<string, [string, number | null]> = {
  auj: ["Aujourd'hui", 0],
  "7j": ["7 jours", 7],
  "30j": ["30 jours", 30],
  tout: ["Tout", null],
};

type Ev = {
  visiteur: string;
  etape: string;
  source: string | null;
  referent: string | null;
  utm_source: string | null;
  utm_medium: string | null;
  utm_campaign: string | null;
  utm_content: string | null;
  appareil: string | null;
  montant: number | null;
  cree_le: string;
};

const euros = (c: number) => (c / 100).toLocaleString("fr-FR", { style: "currency", currency: "EUR" });
const pct = (a: number, b: number) => (b ? `${Math.round((a / b) * 1000) / 10} %` : "–");

// Début de la période, à minuit heure de Paris.
function debutPeriode(jours: number | null): string | null {
  if (jours === null) return null;
  const j = jourParis(new Date(Date.now() - jours * 86400000));
  const decalage = new Intl.DateTimeFormat("en", { timeZone: TZ, timeZoneName: "longOffset" })
    .formatToParts(new Date())
    .find((p) => p.type === "timeZoneName")!
    .value.replace("GMT", "") || "+00:00";
  return new Date(`${j}T00:00:00${decalage}`).toISOString();
}

async function chargerEvenements(depuis: string | null): Promise<Ev[]> {
  const base = db();
  const tout: Ev[] = [];
  for (let page = 0; page < 100; page++) {
    let q = base
      .from("evenements")
      .select("visiteur,etape,source,referent,utm_source,utm_medium,utm_campaign,utm_content,appareil,montant,cree_le")
      .order("cree_le", { ascending: true })
      .range(page * 1000, page * 1000 + 999);
    if (depuis) q = q.gte("cree_le", depuis);
    const { data, error } = await q;
    if (error) throw new Error(error.message);
    tout.push(...(data as Ev[]));
    if (data.length < 1000) break;
  }
  return tout;
}

export default async function Admin({ searchParams }: { searchParams: Promise<{ p?: string; refus?: string }> }) {
  const { p, refus } = await searchParams;

  if (!process.env.ADMIN_MOT_DE_PASSE) {
    return (
      <main className="admin">
        <h1>Admin</h1>
        <p>Ajoute la variable <code>ADMIN_MOT_DE_PASSE</code> sur Vercel pour activer cette page.</p>
      </main>
    );
  }
  if (!(await estAdmin())) {
    return <Connexion titre="Admin" vers="/admin" refus={!!refus} />;
  }

  const periode = p && PERIODES[p] ? p : "7j";
  const depuis = debutPeriode(PERIODES[periode][1]);
  let evs: Ev[];
  try {
    evs = await chargerEvenements(depuis);
  } catch (e) {
    return (
      <main className="admin">
        <h1>Admin</h1>
        <p className="erreur">Lecture impossible : {String(e)}. La table « evenements » existe-t-elle dans Supabase ?</p>
      </main>
    );
  }

  let rapports = db().from("rapports").select("prenom,email,statut,cree_le").order("cree_le", { ascending: false }).limit(15);
  if (depuis) rapports = rapports.gte("cree_le", depuis);
  const { data: ventesRecentes } = await rapports;

  // Profil de chaque visiteur : source et appareil de son premier passage, étapes atteintes.
  type Vis = { source: string; referent: string; campagne: string; appareil: string; etapes: Set<string> };
  const visiteurs = new Map<string, Vis>();
  let ca = 0;
  let ventes = 0;
  const parJour = new Map<string, { vis: Set<string>; ventes: number; ca: number }>();
  for (const e of evs) {
    let v = visiteurs.get(e.visiteur);
    if (!v) {
      v = { source: "inconnue", referent: "", campagne: "", appareil: "", etapes: new Set() };
      visiteurs.set(e.visiteur, v);
    }
    if (e.source && v.source === "inconnue") {
      v.source = e.source;
      v.referent = e.referent ?? "";
      v.campagne = [e.utm_source, e.utm_medium, e.utm_campaign, e.utm_content].filter(Boolean).join(" / ");
      v.appareil = e.appareil ?? "";
    }
    v.etapes.add(e.etape);
    const j = jourParis(new Date(e.cree_le));
    const jour = parJour.get(j) ?? { vis: new Set(), ventes: 0, ca: 0 };
    parJour.set(j, jour);
    if (e.etape === "achat") {
      ventes++;
      ca += e.montant ?? 0;
      jour.ventes++;
      jour.ca += e.montant ?? 0;
    } else {
      jour.vis.add(e.visiteur);
    }
  }
  const liste = [...visiteurs.values()];
  const humains = liste.filter((v) => [...v.etapes].some((x) => x !== "achat"));
  const nb = (etape: string) => liste.filter((v) => v.etapes.has(etape)).length;
  const tunnel = TUNNEL.map(([cle, label]) => ({ cle, label, n: nb(cle) }));
  const entree = Math.max(...tunnel.map((t) => t.n), 1);
  // Part perdue à une étape. Rien quand le chiffre remonte à l'étape d'après : l'étape a pu être sautée,
  // ou ajoutée au suivi en cours de période, et le pourcentage serait faux (« --600 % »).
  const perte = (i: number): number | null => {
    const avant = tunnel[i - 1]?.n;
    if (!avant || tunnel[i].n > avant || (tunnel[i + 1]?.n ?? 0) > tunnel[i].n) return null;
    return 1 - tunnel[i].n / avant;
  };
  const pire = tunnel.reduce(
    (acc, t, i) => ((perte(i) ?? 0) > acc.perte ? { perte: perte(i)!, label: t.label } : acc),
    { perte: 0, label: "" },
  );

  // Tableau par groupe (source, référent, campagne).
  function grouper(cle: (v: Vis) => string) {
    const g = new Map<string, Vis[]>();
    for (const v of humains) {
      const k = cle(v) || "(aucun)";
      g.set(k, [...(g.get(k) ?? []), v]);
    }
    return [...g.entries()]
      .map(([k, vs]) => ({
        k,
        vis: vs.length,
        apercu: vs.filter((v) => v.etapes.has("apercu")).length,
        paiement: vs.filter((v) => v.etapes.has("paiement")).length,
        achat: vs.filter((v) => v.etapes.has("achat")).length,
      }))
      .sort((a, b) => b.vis - a.vis)
      .slice(0, 12);
  }
  const sources = grouper((v) => v.source);
  const referents = grouper((v) => v.referent);
  const campagnes = grouper((v) => v.campagne).filter((c) => c.k !== "(aucun)");
  const appareils = grouper((v) => v.appareil);
  const jours = [...parJour.entries()].sort((a, b) => b[0].localeCompare(a[0])).slice(0, 14);
  const maxJour = Math.max(...jours.map(([, j]) => j.vis.size), 1);

  return (
    <main className="admin">
      <Exclure />
      <header>
        <h1>Trafic</h1>
        <Link className="lien" href="/admin/tableau">Tous mes projets</Link>
        <form action={deconnexion}>
          <button className="lien">Sortir</button>
        </form>
      </header>

      <Contenu periodes={Object.entries(PERIODES).map(([k, [label]]) => [k, label])} actuelle={periode}>

      <section className="kpis">
        <div><span>Visiteurs</span><strong>{humains.length}</strong></div>
        <div><span>Aperçus vus</span><strong>{nb("apercu")}</strong><em>{pct(nb("apercu"), humains.length)}</em></div>
        <div><span>Emails récupérés</span><strong>{nb("cadeau")}</strong><em>{pct(nb("cadeau"), humains.length)}</em></div>
        <div><span>Paiements lancés</span><strong>{nb("paiement")}</strong></div>
        <div><span>Ventes</span><strong>{ventes}</strong><em>{pct(nb("achat"), humains.length)} des visiteurs</em></div>
        <div><span>Chiffre d'affaires</span><strong>{euros(ca)}</strong></div>
      </section>

      <section>
        <h2>Où ils s'arrêtent</h2>
        {pire.label && <p className="petit">Plus grosse perte : <strong>{pire.label}</strong> ({Math.round(pire.perte * 100)} % perdus à cette étape).</p>}
        <div className="tunnel">
          {tunnel.map((t, i) => (
            <div key={t.cle} className="ligne">
              <span className="nom">{t.label}</span>
              <span className="barre"><i style={{ width: `${(t.n / entree) * 100}%` }} /></span>
              <span className="n">{t.n}</span>
              <span className="perte">{perte(i) === null ? "" : `−${Math.round(perte(i)! * 100)} %`}</span>
            </div>
          ))}
        </div>
        <p className="petit">Ont passé la question du prénom : {nb("sans_prenom")}. Ancien quiz, prénom demandé en premier : {nb("prenom")} l'ont vu.</p>
        <p className="petit">Retours de Stripe sans payer : {nb("annule")}. Bouton touché avec l'email ou la case manquants : {nb("incomplet")}.</p>
      </section>

      <section>
        <h2>D'où ils viennent</h2>
        <Tableau titre="Source" lignes={sources} />
      </section>

      {campagnes.length > 0 && (
        <section>
          <h2>Liens UTM</h2>
          <Tableau titre="source / medium / campagne / contenu" lignes={campagnes} />
        </section>
      )}

      <section>
        <h2>Sites d'origine</h2>
        <Tableau titre="Référent" lignes={referents} />
      </section>

      <section>
        <h2>Appareils</h2>
        <Tableau titre="Appareil" lignes={appareils} />
      </section>

      <section>
        <h2>Par jour</h2>
        <div className="tunnel">
          {jours.map(([j, d]) => (
            <div key={j} className="ligne">
              <span className="nom">{new Date(`${j}T12:00:00Z`).toLocaleDateString("fr-FR", { weekday: "short", day: "numeric", month: "short" })}</span>
              <span className="barre"><i style={{ width: `${(d.vis.size / maxJour) * 100}%` }} /></span>
              <span className="n">{d.vis.size}</span>
              <span className="perte">{d.ventes ? `${d.ventes} vente${d.ventes > 1 ? "s" : ""} · ${euros(d.ca)}` : ""}</span>
            </div>
          ))}
          {!jours.length && <p className="petit">Pas encore de visite sur cette période.</p>}
        </div>
      </section>

      <section>
        <h2>Dernières commandes</h2>
        <table>
          <tbody>
            {(ventesRecentes ?? []).map((r, i) => (
              <tr key={i}>
                <td>{new Date(r.cree_le).toLocaleString("fr-FR", { timeZone: TZ, day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" })}</td>
                <td>{r.prenom}</td>
                <td className="gris">{r.email}</td>
                <td className={r.statut === "erreur" ? "ko" : r.statut === "pret" ? "" : "gris"}>
                  {r.statut === "pret" ? "livré" : r.statut === "erreur" ? "erreur" : "en cours"}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
        {!ventesRecentes?.length && <p className="petit">Aucune commande sur cette période.</p>}
      </section>
      </Contenu>
    </main>
  );
}

function Tableau({ titre, lignes }: { titre: string; lignes: { k: string; vis: number; apercu: number; paiement: number; achat: number }[] }) {
  if (!lignes.length) return <p className="petit">Rien pour l'instant.</p>;
  return (
    <table>
      <thead>
        <tr>
          <th>{titre}</th>
          <th>Visiteurs</th>
          <th>Aperçu</th>
          <th>Paiement</th>
          <th>Ventes</th>
          <th>Conv.</th>
        </tr>
      </thead>
      <tbody>
        {lignes.map((l) => (
          <tr key={l.k}>
            <td>{l.k}</td>
            <td>{l.vis}</td>
            <td>{l.apercu}</td>
            <td>{l.paiement}</td>
            <td>{l.achat}</td>
            <td>{pct(l.achat, l.vis)}</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
