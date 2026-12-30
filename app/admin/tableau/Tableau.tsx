"use client";
// Les vignettes viennent d'adresses choisies par Buffer : next/image obligerait à déclarer chaque domaine.
/* oxlint-disable next/no-img-element */
import { useEffect, useState, useSyncExternalStore } from "react";
import type { Projet } from "@/lib/projets";
import type { Donnees, Video } from "@/lib/tableau";

const PERIODES = [7, 30, 90];
const RESEAUX: Record<string, string> = { tiktok: "TikTok", instagram: "Instagram", facebook: "Facebook", youtube: "YouTube" };
const nomReseau = (r: string) => RESEAUX[r] ?? r;

const nf = (n: number) => Math.round(n).toLocaleString("fr-FR");
const virgule = (n: number) => n.toFixed(1).replace(".", ",").replace(",0", "");
const court = (n: number) => (n >= 1e6 ? `${virgule(n / 1e6)} M` : n >= 1e4 ? `${Math.round(n / 1e3)} K` : n >= 1e3 ? `${virgule(n / 1e3)} K` : nf(n));
const euros = (c: number) => (c / 100).toLocaleString("fr-FR", { style: "currency", currency: "EUR", minimumFractionDigits: c % 100 ? 2 : 0 });
const pluriel = (n: number, mot: string) => `${nf(n)} ${mot}${n > 1 ? "s" : ""}`;
const majuscule = (t: string) => t.charAt(0).toUpperCase() + t.slice(1);
const dateJour = (j: string, o: Intl.DateTimeFormatOptions = { day: "numeric", month: "short" }) => new Date(`${j}T12:00:00Z`).toLocaleDateString("fr-FR", o);
const heure = (iso: string) => new Date(iso).toLocaleTimeString("fr-FR", { timeZone: "Europe/Paris", hour: "2-digit", minute: "2-digit" });
function ilYa(iso: string) {
  const min = Math.max(1, Math.round((Date.now() - Date.parse(iso)) / 60000));
  return min < 60 ? `${min} min` : min < 1440 ? `${Math.round(min / 60)} h` : "hier";
}

// La même vidéo sort sur plusieurs réseaux : elle ne fait qu'une carte, avec le total de ses vues et le détail par réseau.
type Groupe = Video & { reseaux: Record<string, number> };
function regrouper(videos: Video[]): Groupe[] {
  const groupes: Groupe[] = [];
  for (const v of videos) {
    // Même légende, ou même fichier quand la légende change d'un réseau à l'autre.
    const g = groupes.find((x) => x.projet === v.projet && x.jour === v.jour && !(v.reseau in x.reseaux) && (x.titre === v.titre || (!!v.film && x.film === v.film)));
    if (!g) groupes.push({ ...v, reseaux: { [v.reseau]: v.vues } });
    else {
      g.reseaux[v.reseau] = v.vues;
      g.vues += v.vues;
      g.lien ??= v.lien;
    }
  }
  return groupes.sort((x, y) => y.vues - x.vues || x.date.localeCompare(y.date));
}
const total = (videos: { vues: number }[]) => videos.reduce((s, v) => s + v.vues, 0);
const ouSortie = (g: Groupe) => Object.keys(g.reseaux).map(nomReseau).join(", ");

function Vignette({ v }: { v: Video }) {
  const [cassee, setCassee] = useState(false);
  const [filmCasse, setFilmCasse] = useState(false);
  if (v.film && !filmCasse) {
    // #t=2 : le titre est écrit à l'écran au bout de deux secondes. On ne télécharge que de quoi montrer cette image.
    return <video src={`${v.film}#t=2`} preload="metadata" muted playsInline tabIndex={-1} aria-hidden="true" onError={() => setFilmCasse(true)} />;
  }
  return v.vignette && !cassee ? <img src={v.vignette} alt="" loading="lazy" referrerPolicy="no-referrer" onError={() => setCassee(true)} /> : <span className="sans-image">{v.titre}</span>;
}

// L'écran affiché est dans l'adresse (#videos, #brumeville…) : le bouton retour du téléphone ramène à l'accueil au lieu de quitter le tableau.
const suivreAdresse = (f: () => void) => {
  addEventListener("hashchange", f);
  return () => removeEventListener("hashchange", f);
};

type Barre = { cle: string; debut: string; fin: string; vues: number; videos?: number };

// Une barre par jour, ou par semaine sur 90 jours où des barres d'un jour seraient trop fines.
function enBarres(jours: string[], parJour: (jour: string, i: number) => { vues: number; videos?: number }): Barre[] {
  const pas = jours.length > 60 ? 7 : 1;
  const barres: Barre[] = [];
  for (let fin = jours.length; fin > 0; fin -= pas) {
    const debut = Math.max(0, fin - pas);
    const lot = jours.slice(debut, fin).map((j, i) => parJour(j, debut + i));
    barres.unshift({
      cle: jours[debut], debut: jours[debut], fin: jours[fin - 1],
      vues: lot.reduce((s, x) => s + x.vues, 0),
      videos: lot[0].videos === undefined ? undefined : lot.reduce((s, x) => s + (x.videos ?? 0), 0),
    });
  }
  return barres;
}

const Barres = ({ barres, vise }: { barres: Barre[]; vise?: number | null }) => {
  const max = Math.max(1, ...barres.map((b) => b.vues));
  return barres.map((b, i) => <i key={b.cle} className={i === vise ? "vise" : ""}><span style={{ height: b.vues ? `max(2px, ${(b.vues / max) * 100}%)` : 0 }} /></i>);
};

const Choix = ({ nom, options, valeur, choisir }: { nom: string; options: [string, string][]; valeur: string; choisir: (v: string) => void }) => (
  <div className="seg" role="group" aria-label={nom}>
    {options.map(([v, l]) => <button key={v} aria-pressed={v === valeur} onClick={() => choisir(v)}>{l}</button>)}
  </div>
);

export function Tableau({ projets, donnees }: { projets: Projet[]; donnees: Donnees }) {
  const vue = useSyncExternalStore(suivreAdresse, () => location.hash.slice(1), () => "");
  const [periode, setPeriode] = useState(30);
  // Les accolades comptent : scrollTo renvoie une promesse dans les Chrome récents, que React prendrait pour un nettoyage.
  useEffect(() => { scrollTo(0, 0); }, [vue]);
  const projet = projets.find((p) => p.cle === vue);
  const ecran = projet ? "projet" : vue === "videos" || vue === "calendrier" ? vue : "accueil";
  const message = donnees.buffer === "absent"
    ? "Buffer n'est pas encore branché : les vues et les vidéos arriveront ici."
    : donnees.buffer === "erreur"
      ? "La dernière lecture de Buffer a échoué. Les vues affichées sont celles d'avant."
      : null;
  const commun = { projets, donnees, periode, setPeriode };
  return (
    <div className="w">
      <nav className="seg pages" aria-label="Pages">
        {[["accueil", "Accueil"], ["videos", "Vidéos"], ["calendrier", "Calendrier"]].map(([v, l]) => (
          <a key={v} href={`#${v}`} aria-current={v === ecran ? "page" : v === "accueil" && projet ? "true" : undefined}>{l}</a>
        ))}
      </nav>
      {message && <p className="info">{message}</p>}
      <main>
        {ecran === "accueil" && <Accueil {...commun} />}
        {projet && <PageProjet key={projet.cle} {...commun} projet={projet} />}
        {ecran === "videos" && <PageVideos projets={projets} donnees={donnees} />}
        {ecran === "calendrier" && <PageCalendrier projets={projets} donnees={donnees} />}
      </main>
    </div>
  );
}

type Commun = { projets: Projet[]; donnees: Donnees; periode: number; setPeriode: (n: number) => void };

function Ouverture({ titre, nombre, note, periode, setPeriode, children }: { titre: string; nombre: number; note: string; periode: number; setPeriode: (n: number) => void; children?: React.ReactNode }) {
  return (
    <section className="ouverture">
      <div className="halo" aria-hidden="true" />
      {children}
      <h1>{titre}</h1>
      <div className="gros">{nf(nombre)}</div>
      <p className="doux">{note}</p>
      <Choix nom="Période" options={PERIODES.map((n) => [String(n), `${n} jours`])} valeur={String(periode)} choisir={(v) => setPeriode(+v)} />
    </section>
  );
}

const noteDe = (groupes: Groupe[], sept: number, donnees: Donnees, mot = "vue") =>
  !groupes.length
    ? donnees.dernierReleve ? "Aucune vidéo sortie sur cette période" : "En attente du premier relevé de Buffer"
    : `${groupes.length > 1 ? `${nf(groupes.length)} vidéos sorties` : "1 vidéo sortie"}. Celles des 7 derniers jours : ${court(sept)} ${mot}${sept > 1 ? "s" : ""}`;

function Accueil({ projets, donnees, periode, setPeriode }: Commun) {
  const { jours } = donnees;
  const montres = jours.slice(-periode);
  // Un compte rattaché à aucun projet se voit dans Vidéos, mais ne compte pas ici : le total doit être celui des cartes.
  const videos = donnees.videos.filter((v) => v.projet && v.jour >= montres[0]);
  const groupes = regrouper(videos);
  const auj = jours[jours.length - 1];
  const duJour = [...regrouper(donnees.videos.filter((v) => v.jour === auj)), ...regrouper(donnees.avenir.filter((v) => v.jour === auj))].sort((a, b) => a.date.localeCompare(b.date));
  const best = groupes[0];
  const site = projets.find((p) => p.site)!;
  const ailleurs = projets.filter((p) => p.adresse).map((p) => p.nom);
  const argent = donnees.site.slice(-periode).reduce((t, d) => ({ visiteurs: t.visiteurs + d.visiteurs, ventes: t.ventes + d.ventes, ca: t.ca + d.ca }), { visiteurs: 0, ventes: 0, ca: 0 });
  return (
    <>
      <Ouverture titre="Vues de tous tes projets" nombre={total(videos)} note={noteDe(groupes, total(videos.filter((v) => v.jour >= jours[jours.length - 7])), donnees)} periode={periode} setPeriode={setPeriode} />
      <div className="cartes">
        {projets.map((p) => {
          const siennes = videos.filter((v) => v.projet === p.cle);
          const reseaux = reseauxDe(donnees, p.cle);
          return (
            <a key={p.cle} className="bloc carte" href={`#${p.cle}`}>
              <span className="qui"><img src={p.icone} alt="" />{p.nom}</span>
              <span><b className="chiffre">{court(total(siennes))}</b><span className="doux">{pluriel(regrouper(siennes).length, "vidéo")}</span></span>
              <span className="barres petites" aria-hidden="true"><Barres barres={enBarres(montres, (j) => ({ vues: total(siennes.filter((v) => v.jour === j)) }))} /></span>
              <span className="detail">
                {reseaux.map((r) => {
                  const l = siennes.filter((v) => v.reseau === r);
                  return <span key={r}><span>{nomReseau(r)}</span><b>{l.length ? court(total(l)) : "–"}</b></span>;
                })}
              </span>
            </a>
          );
        })}
      </div>
      <div className="trois">
        <section className="bloc jour-meme">
          <h2>Aujourd&apos;hui</h2>
          {duJour.map((v) => <Ligne key={v.id} v={v} projets={projets} auj={auj} />)}
          {!duJour.length && <p className="doux">Rien de prévu.</p>}
        </section>
        {best && (
          <section className="bloc meilleure">
            <h2>Meilleure vidéo</h2>
            <div><div className="image"><Vignette v={best} /></div><div><b className="chiffre">{court(best.vues)}</b><p>{best.titre}</p><span className="doux">{nomDe(projets, best)}, {dateJour(best.jour)}</span></div></div>
          </section>
        )}
        <section className="bloc argent">
          <h2>Argent</h2>
          <b className="chiffre">{euros(argent.ca)}</b>
          <p>{pluriel(argent.ventes, "vente")} et {pluriel(argent.visiteurs, "visiteur")} sur {site.nom}</p>
          <ul>{donnees.fil.slice(0, 3).map((f, i) => <li key={i}><span>{f.texte}</span><time className="doux" dateTime={f.quand} suppressHydrationWarning>{ilYa(f.quand)}</time></li>)}</ul>
          {ailleurs.length > 0 && <span className="doux">{ailleurs.join(" et ")} : ventes pas encore branchées.</span>}
        </section>
      </div>
    </>
  );
}

const nomDe = (projets: Projet[], v: Video) => projets.find((p) => p.cle === v.projet)?.nom ?? "Compte non rattaché";
const reseauxDe = (d: Donnees, cle: string) => Object.keys(RESEAUX).filter((r) => [...d.videos, ...d.avenir].some((v) => v.projet === cle && v.reseau === r));

function Ligne({ v, projets, auj }: { v: Groupe; projets: Projet[]; auj: string }) {
  const p = projets.find((x) => x.cle === v.projet);
  const sortie = v.releve !== null || v.jour < auj;
  return (
    <div className="ligne">
      <span className="doux">{heure(v.date)}</span>
      {p ? <img src={p.icone} alt={p.nom} /> : <i />}
      <span className="t">{v.titre}<span className="doux">{ouSortie(v)}</span></span>
      <b>{sortie ? court(v.vues) : ""}</b>
    </div>
  );
}

function Cartes({ videos, projets }: { videos: Groupe[]; projets?: Projet[] }) {
  return (
    <div className="couvertures">
      {videos.map((v) => {
        const icone = projets?.find((p) => p.cle === v.projet)?.icone;
        const reseaux = Object.entries(v.reseaux);
        const carte = (
          <>
            <div className="image"><Vignette v={v} />{icone && <img className="pastille" src={icone} alt="" />}</div>
            <b className="v">{court(v.vues)}</b>
            <p>{v.titre}</p>
            <span className="doux">{projets && `${nomDe(projets, v)}, `}{dateJour(v.jour)}</span>
            {reseaux.length > 1 && <span className="detail">{reseaux.map(([r, n]) => <span key={r}><span>{nomReseau(r)}</span><span>{court(n)}</span></span>)}</span>}
          </>
        );
        return v.lien ? <a key={v.id} className="couv" href={v.lien} target="_blank" rel="noreferrer">{carte}</a> : <div key={v.id} className="couv">{carte}</div>;
      })}
    </div>
  );
}

function PageProjet({ projets, donnees, periode, setPeriode, projet }: Commun & { projet: Projet }) {
  const { jours } = donnees;
  const [choix, setChoix] = useState<string | null>(null);
  const [gagnees, setGagnees] = useState(false);
  const [vise, setVise] = useState<number | null>(null);
  const reseaux = reseauxDe(donnees, projet.cle);
  const reseau = choix && reseaux.includes(choix) ? choix : null;
  const mot = reseau === "facebook" ? "affichage" : "vue"; // Buffer ne donne pas les lectures de Facebook
  const montres = jours.slice(-periode);
  const siennes = donnees.videos.filter((v) => v.projet === projet.cle && v.jour >= montres[0]);
  const videos = reseau ? siennes.filter((v) => v.reseau === reseau) : siennes;
  const groupes = regrouper(videos);
  const avenir = regrouper(donnees.avenir.filter((v) => v.projet === projet.cle && (!reseau || v.reseau === reseau))).sort((a, b) => a.date.localeCompare(b.date));

  // Les vues gagnées chaque jour ne sont connues qu'après une semaine de relevés.
  const parGain = gagnees && !donnees.parSortie;
  const gains = donnees.gains[projet.cle];
  const decalage = jours.length - periode;
  const barres = enBarres(montres, (j, i) =>
    parGain
      ? { vues: (reseau ? [reseau] : Object.keys(gains)).reduce((s, r) => s + (gains[r]?.[decalage + i] ?? 0), 0) }
      : { vues: total(videos.filter((v) => v.jour === j)), videos: groupes.filter((v) => v.jour === j).length },
  );
  const lue = vise === null ? null : barres[vise];
  const viser = (e: React.PointerEvent<HTMLDivElement>) => {
    const r = e.currentTarget.getBoundingClientRect();
    setVise(Math.max(0, Math.min(barres.length - 1, Math.floor(((e.clientX - r.left) / r.width) * barres.length))));
  };
  const site = projet.site && !reseau ? donnees.site.slice(-periode) : null; // visites et ventes n'ont pas de réseau
  const somme = (m: "visiteurs" | "ventes" | "ca") => site!.reduce((s, d) => s + d[m], 0);
  return (
    <>
      <Ouverture titre={projet.nom + (reseau ? ` sur ${nomReseau(reseau)}` : "")} nombre={total(videos)} note={noteDe(groupes, total(videos.filter((v) => v.jour >= jours[jours.length - 7])), donnees, mot)} periode={periode} setPeriode={(n) => { setPeriode(n); setVise(null); }}>
        <nav className="bascule" aria-label="Projets">
          {projets.map((p) => <a key={p.cle} href={`#${p.cle}`} aria-label={p.nom} aria-current={p === projet ? "page" : undefined}><img src={p.icone} alt="" /></a>)}
        </nav>
      </Ouverture>
      {reseaux.length > 1 && (
        <div className="onglets" role="group" aria-label="Réseaux">
          {[null, ...reseaux].map((r) => {
            const l = r ? siennes.filter((v) => v.reseau === r) : siennes;
            return <button key={r} className="bloc" aria-pressed={r === reseau} onClick={() => { setChoix(r); setVise(null); }}><span className="doux">{r ? nomReseau(r) : "Tous les réseaux"}</span><b>{l.length ? court(total(l)) : "–"}</b></button>;
          })}
        </div>
      )}
      <div className="deux">
        <section className="bloc">
          <div className="titre-bloc">
            <h2>{majuscule(mot)}s {parGain ? (reseau === "facebook" ? "gagnés" : "gagnées") : periode > 60 ? "par semaine de sortie" : "par jour de sortie"}</h2>
            {!donnees.parSortie && <Choix nom="Compter les vues" options={[["sortie", "Jour de sortie"], ["gain", "Gagnées"]]} valeur={parGain ? "gain" : "sortie"} choisir={(v) => { setGagnees(v === "gain"); setVise(null); }} />}
          </div>
          <p className="doux lecture">
            {lue
              ? `${lue.debut === lue.fin ? dateJour(lue.fin) : `${dateJour(lue.debut)} au ${dateJour(lue.fin)}`} : ${pluriel(lue.vues, mot)}${lue.videos === undefined ? "" : `, ${pluriel(lue.videos, "vidéo")}`}`
              : parGain && donnees.debutVues && donnees.debutVues > montres[0] ? `Connues depuis le ${dateJour(donnees.debutVues)}` : "Touche une barre pour lire le détail"}
          </p>
          <div className="barres graphe" role="img" aria-label={`${majuscule(mot)}s sur ${periode} jours`} onPointerMove={viser} onPointerDown={viser} onPointerLeave={(e) => e.pointerType === "mouse" && setVise(null)}><Barres barres={barres} vise={vise} /></div>
          <div className="bornes doux"><span>{dateJour(montres[0])}</span><span>Aujourd&apos;hui</span></div>
          {reseau === "facebook" && <p className="doux">Buffer compte ici les passages à l&apos;écran, pas les lectures de la vidéo.</p>}
        </section>
        <section className="bloc avenir">
          <h2>À venir</h2>
          {avenir.slice(0, 5).map((v) => <div key={v.id}><div className="t">{v.titre}</div><span className="doux">{v.jour === jours[jours.length - 1] ? "Aujourd'hui" : majuscule(dateJour(v.jour, { weekday: "short", day: "numeric", month: "short" }))} à {heure(v.date)}{!reseau && `, ${ouSortie(v)}`}</span></div>)}
          {!avenir.length && <p className="doux">Rien de programmé.</p>}
        </section>
      </div>
      {site && (
        <div className="etapes">
          <div className="bloc"><span className="doux">Visiteurs</span><b>{nf(somme("visiteurs"))}</b></div>
          <div className="bloc"><span className="doux">Ventes</span><b>{nf(somme("ventes"))}</b></div>
          <div className="bloc"><span className="doux">Revenu avant frais Stripe</span><b>{euros(somme("ca"))}</b></div>
        </div>
      )}
      {projet.adresse && !reseau && <p className="info">Les visites et les ventes de {projet.adresse} ne sont pas encore branchées.</p>}
      {groupes.length > 0 && <><h2 className="grand">Ses meilleures vidéos</h2><Cartes videos={groupes.slice(0, 14)} /></>}
    </>
  );
}

const filtres = (projets: Projet[]): [string, string][] => [["", "Tous"], ...projets.map((p): [string, string] => [p.cle, p.nom])];

function PageVideos({ projets, donnees }: { projets: Projet[]; donnees: Donnees }) {
  const [cle, setCle] = useState("");
  const [montrees, setMontrees] = useState(28);
  const videos = regrouper(donnees.videos.filter((v) => !cle || v.projet === cle));
  return (
    <>
      <div className="tete"><h1>Toutes tes vidéos</h1><Choix nom="Projet" options={filtres(projets)} valeur={cle} choisir={(v) => { setCle(v); setMontrees(28); }} /></div>
      {videos.length ? <Cartes videos={videos.slice(0, montrees)} projets={projets} /> : <p className="doux">Aucune vidéo pour l&apos;instant.</p>}
      {videos.length > montrees && <button className="plus" onClick={() => setMontrees(montrees + 28)}>Voir plus</button>}
    </>
  );
}

function PageCalendrier({ projets, donnees }: { projets: Projet[]; donnees: Donnees }) {
  const { jours } = donnees;
  const auj = jours[jours.length - 1];
  const [cle, setCle] = useState("");
  const [mois, setMois] = useState(auj.slice(0, 7));
  const [jour, setJour] = useState(auj);
  const aMoi = (v: Video) => !cle || v.projet === cle;
  const sorties = regrouper(donnees.videos.filter(aMoi));
  const avenir = regrouper(donnees.avenir.filter(aMoi));
  const dernier = donnees.avenir.reduce((m, v) => (v.jour > m ? v.jour : m), auj).slice(0, 7);
  const liste: string[] = [];
  for (const d = new Date(`${jours[0].slice(0, 7)}-15T12:00:00Z`); d.toISOString().slice(0, 7) <= dernier; d.setUTCMonth(d.getUTCMonth() + 1)) liste.push(d.toISOString().slice(0, 7));
  const premier = new Date(`${mois}-01T12:00:00Z`);
  const vides = (premier.getUTCDay() + 6) % 7;
  const nbJours = new Date(Date.UTC(premier.getUTCFullYear(), premier.getUTCMonth() + 1, 0)).getUTCDate();
  const duJour = [...sorties, ...avenir].filter((v) => v.jour === jour).sort((a, b) => a.date.localeCompare(b.date));
  return (
    <>
      <div className="tete">
        <h1>{majuscule(dateJour(`${mois}-01`, { month: "long", year: "numeric" }))}</h1>
        <Choix nom="Mois" options={liste.map((m) => [m, majuscule(dateJour(`${m}-01`, { month: "short" }))])} valeur={mois} choisir={(m) => { setMois(m); setJour(m === auj.slice(0, 7) ? auj : `${m}-01`); }} />
        <Choix nom="Projet" options={filtres(projets)} valeur={cle} choisir={setCle} />
      </div>
      <div className="mois">
        {["Lun", "Mar", "Mer", "Jeu", "Ven", "Sam", "Dim"].map((j) => <span key={j} className="doux">{j}</span>)}
        {Array.from({ length: nbJours }, (_, i) => {
          const j = `${mois}-${String(i + 1).padStart(2, "0")}`;
          const faites = sorties.filter((v) => v.jour === j);
          const prevues = avenir.filter((v) => v.jour === j).length;
          const vues = total(faites);
          // Échelle en puissances de dix : sinon un jour à 25 000 vues éteint tous ceux à 1 000.
          const force = vues ? Math.min(0.62, Math.max(0.07, (Math.log10(vues) - 1.8) * 0.21)) : 0;
          const note = [faites.length && pluriel(faites.length, "vidéo"), prevues && `${faites.length ? "+" : ""}${pluriel(prevues, "prévue")}`].filter(Boolean).join(", ");
          return (
            <button key={j} className={prevues ? "prevu" : ""} aria-pressed={j === jour} aria-label={`${dateJour(j, { day: "numeric", month: "long" })}, ${note || "aucune vidéo"}${faites.length ? `, ${pluriel(vues, "vue")}` : ""}`} onClick={() => setJour(j)} style={{ gridColumnStart: i ? undefined : vides + 1, background: vues ? `rgb(80 200 125 / ${force.toFixed(2)})` : undefined }}>
              <span>{i + 1}</span>
              <span><b>{faites.length ? court(vues) : prevues ? `+${prevues}` : ""}</b><small>{note}</small></span>
            </button>
          );
        })}
      </div>
      <p className="doux">Plus c&apos;est vert, plus les vidéos sorties ce jour-là ont été vues. En pointillé, ce qui est programmé.</p>
      <section className="bloc du-jour">
        <h2>{majuscule(dateJour(jour, { weekday: "long", day: "numeric", month: "long" }))}</h2>
        {duJour.map((v) => <Ligne key={v.id} v={v} projets={projets} auj={auj} />)}
        {!duJour.length && <p className="doux">Aucune vidéo ce jour-là.</p>}
      </section>
    </>
  );
}
