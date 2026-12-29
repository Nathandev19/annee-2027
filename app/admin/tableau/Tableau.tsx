"use client";
// Les vignettes viennent d'adresses choisies par Buffer : next/image obligerait à déclarer chaque domaine.
/* oxlint-disable next/no-img-element */
import { useEffect, useRef, useState } from "react";
import type { Projet } from "@/lib/projets";
import type { Donnees, Jour, Video } from "@/lib/tableau";

const TOUT = { cle: "tout", nom: "Tout", teinte: "#b4bdca", icone: "/tableau/tout-icone.jpg", image: "/tableau/tout.jpg" };
const PERIODES = [7, 30, 90];
const RESEAUX: Record<string, string> = { tiktok: "TikTok", instagram: "Instagram", facebook: "Facebook", youtube: "YouTube" };
const nomReseau = (r: string) => RESEAUX[r] ?? r;
// Une teinte par réseau : on voit d'un coup d'œil dans quelle vue on est.
const TEINTES: Record<string, string> = { tiktok: "#8fb5b3", instagram: "#c092ac", facebook: "#93a7cc", youtube: "#c48f86" };
type Mesure = "vues" | "visiteurs" | "ca";
const MESURES: [Mesure, string][] = [["vues", "Vues"], ["visiteurs", "Visiteurs"], ["ca", "Revenu"]];

const nf = (n: number) => Math.round(n).toLocaleString("fr-FR");
const virgule = (n: number) => n.toFixed(1).replace(".", ",").replace(",0", "");
const court = (n: number) => (n >= 1e6 ? `${virgule(n / 1e6)} M` : n >= 1e4 ? `${Math.round(n / 1e3)} K` : n >= 1e3 ? `${virgule(n / 1e3)} K` : nf(n));
const euros = (c: number) => (c / 100).toLocaleString("fr-FR", { style: "currency", currency: "EUR", minimumFractionDigits: c % 100 ? 2 : 0 });
const pluriel = (n: number, mot: string) => `${nf(n)} ${mot}${n > 1 ? "s" : ""}`;
const dateJour = (j: string, o: Intl.DateTimeFormatOptions = { day: "numeric", month: "short" }) => new Date(`${j}T12:00:00Z`).toLocaleDateString("fr-FR", o);
const somme = (a: Jour[], m: keyof Jour) => a.reduce((s, d) => s + d[m], 0);
const palier = (n: number) => {
  for (let base = 10; ; base *= 10) for (const k of [1, 2.5, 5]) if (base * k > n) return base * k;
};
const heure = (iso: string) => new Date(iso).toLocaleTimeString("fr-FR", { timeZone: "Europe/Paris", hour: "2-digit", minute: "2-digit" });
function ilYa(iso: string) {
  const min = Math.max(1, Math.round((Date.now() - Date.parse(iso)) / 60000));
  return min < 60 ? `${min} min` : min < 1440 ? `${Math.round(min / 60)} h` : "hier";
}

function Vignette({ v }: { v: Video }) {
  const [cassee, setCassee] = useState(false);
  const [filmCasse, setFilmCasse] = useState(false);
  if (v.film && !filmCasse) {
    // #t=2 : le titre est écrit à l'écran au bout de deux secondes. On ne télécharge que de quoi montrer cette image.
    return <video src={`${v.film}#t=2`} preload="metadata" muted playsInline tabIndex={-1} aria-hidden="true" onError={() => setFilmCasse(true)} />;
  }
  return v.vignette && !cassee ? <img src={v.vignette} alt="" referrerPolicy="no-referrer" onError={() => setCassee(true)} /> : <span className="sans-image">{v.titre}</span>;
}

// La même vidéo sort sur plusieurs réseaux : dans la vue d'ensemble elle ne compte qu'une fois, avec le total de ses vues.
function regrouper(videos: Video[]): (Video & { reseaux: string[] })[] {
  const groupes: (Video & { reseaux: string[] })[] = [];
  for (const v of videos) {
    // Même légende, ou même fichier quand la légende change d'un réseau à l'autre.
    const g = groupes.find((x) => x.projet === v.projet && x.jour === v.jour && !x.reseaux.includes(v.reseau) && (x.titre === v.titre || (!!v.film && x.film === v.film)));
    if (!g) groupes.push({ ...v, reseaux: [v.reseau] });
    else {
      g.reseaux.push(v.reseau);
      g.vues += v.vues;
      g.lien ??= v.lien;
    }
  }
  return groupes.sort((x, y) => y.vues - x.vues || x.date.localeCompare(y.date));
}
const ouSortie = (r: string[]) => (r.length > 1 ? `${r.length} réseaux` : nomReseau(r[0]));

const Rond = ({ icone }: { icone?: string }) => <img className="ic" src={icone} alt="" />;

export function Tableau({ projets, donnees }: { projets: Projet[]; donnees: Donnees }) {
  const { jours } = donnees;
  const [cle, setCle] = useState(TOUT.cle);
  const [periode, setPeriode] = useState(30);
  const [choix, setChoix] = useState<Mesure | null>(null);
  const [filtre, setFiltre] = useState<string | null>(null); // onglet choisi, null pour la vue d'ensemble

  const projet = projets.find((p) => p.cle === cle);
  const aMoi = (x: { projet: string | null }) => !projet || x.projet === projet.cle;
  const reseaux = Object.keys(RESEAUX).filter((r) => [...donnees.videos, ...donnees.avenir].some((v) => aMoi(v) && v.reseau === r));
  // Un projet présent sur un seul réseau n'a pas besoin d'onglets : sa vue d'ensemble dit déjà tout.
  const reseau = reseaux.length > 1 && filtre && reseaux.includes(filtre) ? filtre : null;
  const teinte = reseau ? TEINTES[reseau] : (projet?.teinte ?? TOUT.teinte);
  const brute: Jour[] = projet
    ? donnees.series[projet.cle]
    : jours.map((_, i) =>
        projets.reduce((t, p) => {
          const d = donnees.series[p.cle][i];
          return { vues: t.vues + d.vues, sorties: t.sorties + d.sorties, visiteurs: t.visiteurs + d.visiteurs, ventes: t.ventes + d.ventes, ca: t.ca + d.ca };
        }, { vues: 0, sorties: 0, visiteurs: 0, ventes: 0, ca: 0 }),
      );
  const { parSortie } = donnees;
  const serie = brute.map((d, i) => {
    if (!reseau) return parSortie ? { ...d, vues: d.sorties } : d;
    return { ...d, ventes: 0, vues: projets.filter((p) => !projet || p.cle === projet.cle).reduce((s, p) => s + (donnees.parReseau[p.cle][reseau]?.[i][parSortie ? "sorties" : "vues"] ?? 0), 0) };
  });
  const site = !reseau && (!projet || projet.site); // visites et ventes n'ont pas de réseau
  const ailleurs = projet?.adresse; // un site et des ventes existent, mais on ne les lit pas encore
  const relie = !projet || projet.canaux.length > 0;
  const dansLaVue = (v: Video) => aMoi(v) && (!reseau || v.reseau === reseau);
  const videos = regrouper(donnees.videos.filter(dansLaVue));
  const avenir = regrouper(donnees.avenir.filter(dansLaVue)).sort((x, y) => x.date.localeCompare(y.date));
  const mot = reseau === "facebook" ? "affichage" : "vue"; // Buffer ne donne pas les lectures de Facebook
  const fil = donnees.fil.filter(aMoi).slice(0, 6);
  const total = videos.reduce((s, v) => s + v.vues, 0);
  const a = serie.slice(-periode);
  const auj = serie[serie.length - 1];
  const hier = serie[serie.length - 2];

  // Le gros chiffre : les vues si on en a, sinon les visiteurs. Les vues datent du dernier relevé, jamais « en direct ».
  const releve = reseau ? donnees.videos.filter(dansLaVue).reduce<string | null>((m, v) => (v.releve && (!m || v.releve > m) ? v.releve : m), null) : donnees.dernierReleve;
  const gagnees = releve && !parSortie ? (serie[jours.indexOf(releve)]?.vues ?? 0) : 0;
  const gros = videos.length
    ? gagnees
      ? { n: gagnees, quoi: `${mot}s ${reseau === "facebook" ? "gagnés" : "gagnées"}`, quand: `relevé du ${dateJour(releve!)}` }
      : { n: total, quoi: reseau ? `${mot}s sur ${nomReseau(reseau)}` : "vues sur toutes tes vidéos", quand: releve ? `relevé du ${dateJour(releve)}` : "en attente du premier relevé" }
    : site
      ? { n: auj.visiteurs, quoi: auj.visiteurs > 1 ? "visiteurs" : "visiteur", quand: "aujourd'hui" }
      : null;
  const pastilles = site
    ? [
        `${pluriel(auj.visiteurs, "visiteur")} aujourd'hui`,
        `${pluriel(auj.ventes + hier.ventes, "vente")} depuis hier`,
        ...(auj.ca + hier.ca ? [euros(auj.ca + hier.ca)] : []),
      ]
    : reseau
      ? [
          pluriel(videos.length, "vidéo"),
          ...(videos.length ? [`${court(total / videos.length)} en moyenne`] : []),
          ...(avenir.length ? [`${nf(avenir.length)} à venir`] : []),
        ]
      : [];

  const mesures = MESURES.filter(([m]) => (m === "vues" ? relie : site));
  const mesure = choix && mesures.some(([m]) => m === choix) ? choix : (mesures.find(([m]) => a.some((d) => d[m]))?.[0] ?? mesures[0]?.[0]);
  // La courbe des vues commence au premier jour connu, plutôt que sur de faux zéros.
  const debut = parSortie ? jours[serie.findIndex((d) => d.vues)] : donnees.debutVues;
  const connus = mesure === "vues" && debut ? Math.max(7, jours.length - jours.indexOf(debut)) : periode;
  const montres = Math.min(periode, connus);
  const vues = somme(a, "vues");
  const visiteurs = somme(a, "visiteurs");
  const ventes = somme(a, "ventes");
  const partiel = parSortie ? "des vidéos sorties" : debut && debut > jours[jours.length - periode] ? `depuis le ${dateJour(debut)}` : "sur les réseaux";
  const moyenne = videos.length ? total / videos.length : 0;
  const ca30 = somme(serie.slice(-30), "ca") / 100;
  const vis30 = somme(serie.slice(-30), "visiteurs");
  const paliers = [
    ...(site ? [["Revenu sur 30 jours", ca30, palier(ca30), " €"], ["Visiteurs sur 30 jours", vis30, palier(vis30), ""]] : []),
    ...(videos.length ? [[reseau === "facebook" ? "Affichages en tout" : "Vues en tout", total, palier(total), ""], ["Meilleure vidéo", videos[0].vues, palier(videos[0].vues), ""]] : []),
  ] as [string, number, number, string][];

  const message = !relie
    ? "Les réseaux de ce projet ne sont pas encore reliés au tableau, leurs vues ne peuvent pas remonter."
    : donnees.buffer === "absent"
      ? "Buffer n'est pas encore branché : les vues et les vidéos arriveront ici."
      : donnees.buffer === "erreur"
        ? "La dernière lecture de Buffer a échoué. Les vues affichées sont celles d'avant."
        : null;

  const calendrier = relie && (donnees.buffer === "ok" || avenir.length > 0) && <Avenir jours={jours} videos={avenir} reseau={reseau} />;

  return (
    <div style={{ "--ac": teinte } as React.CSSProperties}>
      <nav className="bulles" aria-label="Projets">
        {[TOUT, ...projets].map((p) => (
          <button key={p.cle} aria-pressed={cle === p.cle} onClick={() => { setCle(p.cle); setChoix(null); }}>
            <span className="r"><Rond icone={p.icone} /></span>
            {p.nom}
          </button>
        ))}
      </nav>

      {reseaux.length > 1 && (
        <div className="onglets" role="group" aria-label="Réseaux">
          <div className="seg">
            {[null, ...reseaux].map((r) => <button key={r} aria-pressed={r === reseau} onClick={() => setFiltre(r)}>{r ? nomReseau(r) : "Ensemble"}</button>)}
          </div>
        </div>
      )}

      <div className="ouverture">
        <div className="art">
          <img key={cle} className={cle} src={(projet ?? TOUT).image} alt="" />
        </div>
        <div className="w">
          <div className="quand">{projet?.nom ?? "Tous tes projets"}{reseau && ` sur ${nomReseau(reseau)}`}{gros ? `, ${gros.quand}` : ""}</div>
          <h1 className="gros">{gros ? nf(gros.n) : "–"}</h1>
          <p>{gros?.quoi ?? "Pas encore de chiffres"}</p>
          {pastilles.length > 0 && <div className="pastilles">{pastilles.map((t) => <span key={t}>{t}</span>)}</div>}
        </div>
      </div>

      <main className="w grille">
        {message && <p className="info s12">{message}</p>}

        {mesure && (
          <section className="s12">
            <div className="titre-bloc">
              <div>
                <h2>{reseau === "facebook" ? (parSortie ? "Affichages selon le jour de sortie" : "Affichages par jour") : mesure === "vues" ? (parSortie ? "Vues selon le jour de sortie" : "Vues par jour") : mesure === "ca" ? "Revenu par jour" : "Visiteurs par jour"}</h2>
                <div className="doux">
                  {mesure === "vues" && parSortie
                    ? "Les vues gagnées chaque jour s'afficheront ici après une semaine de relevés. "
                    : videos.length > 0 && "Chaque miniature est posée le jour où la vidéo est sortie. "}
                  {videos.length > 1 && "+2 : deux autres vidéos au même endroit. "}
                  {reseau === "facebook" && "Buffer compte ici les passages à l'écran, pas les lectures de la vidéo. "}
                  {site && ventes > 0 && "Les points verts sont les ventes."}
                </div>
              </div>
              <div className="reglages">
                {mesures.length > 1 && (
                  <div className="seg" role="group" aria-label="Mesure">
                    {mesures.map(([m, l]) => <button key={m} aria-pressed={m === mesure} onClick={() => setChoix(m)}>{l}</button>)}
                  </div>
                )}
                <div className="seg" role="group" aria-label="Période">
                  {PERIODES.map((n) => <button key={n} aria-pressed={n === periode} onClick={() => setPeriode(n)}>{n} j</button>)}
                </div>
              </div>
            </div>
            <Courbe jours={jours.slice(-montres)} serie={serie.slice(-montres)} mesure={mesure} parSortie={parSortie} teinte={teinte} videos={videos} mot={mot} />
          </section>
        )}

        {!reseau && <section className="s12">
          <div className="titre-bloc"><h2>De la vue à l&apos;argent</h2><span className="doux">{periode} derniers jours</span></div>
          <div className="etapes">
            <div>Vues<b>{debut && relie ? court(vues) : "–"}</b><span className="doux">{!relie ? "compte pas relié" : debut ? partiel : "en attente de Buffer"}</span></div>
            <div>Visiteurs<b>{site ? nf(visiteurs) : "–"}</b><span className="doux">{site ? "sur ton site" : ailleurs ? `${ailleurs} pas encore branché` : "pas encore de site"}</span></div>
            <div>Ventes<b>{site ? nf(ventes) : "–"}</b><span className="doux">{!site ? (ailleurs ? "pas encore branchées" : "pas encore de produit") : visiteurs ? `${virgule((ventes / visiteurs) * 100)} % des visiteurs` : "aucun visiteur"}</span></div>
            <div>Revenu<b>{site ? euros(somme(a, "ca")) : "–"}</b><span className="doux">{site ? "avant frais Stripe" : ailleurs ? "pas encore branché" : "rien à encaisser"}</span></div>
          </div>
        </section>}

        {videos.length > 0 && (
          <section className="s8">
            <div className="titre-bloc"><h2>Tes vidéos</h2><span className="doux">Les plus vues d&apos;abord</span></div>
            <div className="couvertures" tabIndex={0} role="group" aria-label="Vidéos">
              {videos.slice(0, 20).map((v) => {
                const carte = (
                  <>
                    <div className="p">
                      <Vignette v={v} />
                      {videos.length > 2 && v.vues > moyenne * 1.3 && <span className="x">×{virgule(v.vues / moyenne)} ta moyenne</span>}
                      <div className="v">{court(v.vues)}</div>
                    </div>
                    <p>{v.titre}</p>
                    <span className="doux">{!reseau && `${ouSortie(v.reseaux)}, `}{dateJour(v.jour)}</span>
                  </>
                );
                return v.lien ? <a key={v.id} className="couv" href={v.lien} target="_blank" rel="noreferrer">{carte}</a> : <div key={v.id} className="couv">{carte}</div>;
              })}
            </div>
          </section>
        )}

        {!reseau && <section className={videos.length ? "s4" : "s6"}>
          <div className="titre-bloc"><h2>Depuis hier</h2></div>
          <ul className="fil">
            {fil.map((f, i) => (
              <li key={i} className={f.vente ? "vente" : ""}>
                <span className="a"><Rond icone={projets.find((p) => p.cle === f.projet)?.icone} /></span>
                <span className="t">{f.texte}</span>
                <time dateTime={f.quand} suppressHydrationWarning>{ilYa(f.quand)}</time>
              </li>
            ))}
            {!fil.length && <li className="doux">Rien de nouveau depuis hier.</li>}
          </ul>
        </section>}

        {!reseau && calendrier}

        {paliers.length > 0 && (
          <section className={videos.length ? "s4" : "s6"}>
            <div className="titre-bloc"><h2>Prochains paliers</h2></div>
            <ul className="paliers">
              {paliers.map(([l, n, but, u]) => (
                <li key={l}>
                  <div className="l"><span>{l}</span><strong>{nf(n)} / {nf(but)}{u}</strong></div>
                  <div className="jauge"><i style={{ width: `${Math.min(100, (n / but) * 100)}%` }} /></div>
                </li>
              ))}
            </ul>
          </section>
        )}

        {reseau && calendrier}
      </main>
    </div>
  );
}

function Avenir({ jours, videos, reseau }: { jours: string[]; videos: (Video & { reseaux: string[] })[]; reseau: string | null }) {
  const base = new Date(`${jours[jours.length - 1]}T12:00:00Z`);
  const semaine = Array.from({ length: 7 }, (_, i) => new Date(+base + i * 86400000).toISOString().slice(0, 10));
  return (
    <section className={reseau ? "s12" : "s8"}>
      <div className="titre-bloc"><h2>À venir</h2><span className="doux">7 prochains jours</span></div>
      <div className="semaine" tabIndex={0} role="group" aria-label="Calendrier">
        {semaine.map((j, i) => {
          const du = videos.filter((v) => v.jour === j);
          return (
            <div key={j} className={i ? "" : "auj"}>
              <div className="d">{i ? dateJour(j, { weekday: "short", day: "numeric" }) : "Aujourd'hui"}</div>
              {du.length ? (
                <>
                  <div className="c"><Vignette v={du[0]} /></div>
                  {du.map((v) => <small key={v.id}><strong>{heure(v.date)}</strong> {reseau ? v.titre : ouSortie(v.reseaux)}</small>)}
                </>
              ) : (
                <div className="e">Rien de prévu</div>
              )}
            </div>
          );
        })}
      </div>
    </section>
  );
}

function Courbe({ jours, serie, mesure, parSortie, teinte, videos, mot }: { jours: string[]; serie: Jour[]; mesure: Mesure; parSortie: boolean; teinte: string; videos: Video[]; mot: string }) {
  const boite = useRef<HTMLDivElement>(null);
  const [W, setW] = useState(0);
  const [vise, setVise] = useState<number | null>(null);
  useEffect(() => {
    const ro = new ResizeObserver(([e]) => setW(e.contentRect.width));
    ro.observe(boite.current!);
    return () => ro.disconnect();
  }, []);

  const petit = W < 600;
  const H = petit ? 290 : 360;
  const n = serie.length;
  const haut = (petit ? 48 : 62) + 22;
  const bas = H - 52;
  const max = Math.max(...serie.map((d) => d[mesure])) * 1.05 || 1;
  const X = (i: number) => 6 + (i / (n - 1)) * (W - 12);
  const Y = (v: number) => bas - (v / max) * (bas - haut);
  const ecrire = (v: number) => (mesure === "ca" ? euros(v) : court(v));

  let trace = "";
  serie.forEach((d, i) => {
    const x = X(i), y = Y(d[mesure]);
    if (!i) return void (trace = `M${x},${y}`);
    const m = (X(i - 1) + x) / 2;
    trace += `C${m},${Y(serie[i - 1][mesure])} ${m},${y} ${x},${y}`;
  });

  // Graduations rondes, deux à quatre lignes.
  const unite = mesure === "ca" ? 100 : 1;
  let pas = unite;
  for (let k = 0; max / pas > 4; k++) pas = unite * 10 ** Math.floor(k / 3) * [1, 2, 5][k % 3];
  const lignes = max > 1 ? Array.from({ length: Math.floor(max / pas) }, (_, i) => (i + 1) * pas) : [];
  const nbDates = petit ? 4 : 7;
  const reperes = [...new Set(Array.from({ length: nbDates }, (_, i) => Math.round((i * (n - 1)) / (nbDates - 1))))];
  const maxVentes = Math.max(...serie.map((d) => d.ventes), 1);

  // Une miniature par endroit de la courbe, la vidéo la plus vue d'abord. Les autres sont comptées dessus (« +2 »).
  const posees: { v: Video; i: number; x: number; autres: number }[] = [];
  for (const v of videos) {
    const i = jours.indexOf(v.jour);
    if (i < 0 || !v.vignette) continue;
    const x = Math.max(petit ? 18 : 23, Math.min(W - (petit ? 18 : 23), X(i)));
    const place = posees.find((p) => p.i === i) ?? posees.find((p) => Math.abs(p.x - x) < (petit ? 37 : 48));
    if (place) place.autres++;
    else posees.push({ v, i, x, autres: 0 });
  }

  const viser = (clientX: number) => {
    const r = boite.current!.getBoundingClientRect();
    setVise(Math.max(0, Math.min(n - 1, Math.round(((clientX - r.left - 6) / (W - 12)) * (n - 1)))));
  };
  const q = vise === null ? null : serie[vise];
  const duJour = vise === null ? [] : videos.filter((v) => v.jour === jours[vise]);
  const legende = !q ? "" : mesure === "ca" ? euros(q.ca) : mesure === "visiteurs" ? pluriel(q.visiteurs, "visiteur")
    : parSortie && !q.vues ? (duJour.length ? "En attente de Buffer" : "Pas de vidéo") : pluriel(q.vues, mot);
  return (
    <div className="graphe" ref={boite} style={{ height: H }} onPointerMove={(e) => viser(e.clientX)} onPointerDown={(e) => viser(e.clientX)} onPointerLeave={() => setVise(null)}>
      {W > 0 && (
        <>
          <svg role="img" aria-label="Courbe par jour" viewBox={`0 0 ${W} ${H}`}>
            <defs><linearGradient id="fond" x1="0" y1="0" x2="0" y2="1"><stop stopColor={teinte} stopOpacity=".42" /><stop offset="1" stopColor={teinte} stopOpacity="0" /></linearGradient></defs>
            {lignes.map((v) => <g key={v}><line x1="0" x2={W} y1={Y(v)} y2={Y(v)} stroke="#ffffff1c" /><text x="0" y={Y(v) - 5}>{ecrire(v)}</text></g>)}
            <path d={`${trace}L${X(n - 1)},${bas}L${X(0)},${bas}Z`} fill="url(#fond)" />
            <path d={trace} fill="none" stroke={teinte} strokeWidth="3" strokeLinecap="round" />
            <line x1="0" x2={W} y1={bas} y2={bas} stroke="#ffffff40" />
            {serie.map((d, i) => d.ventes > 0 && <circle key={jours[i]} cx={X(i)} cy={bas + 18} r={(petit ? 2 : 3) + 3 * Math.sqrt(d.ventes / maxVentes)} fill="#7fb394" />)}
            {reperes.map((i) => <text key={i} x={X(i)} y={H - 2} textAnchor={!i ? "start" : i === n - 1 ? "end" : "middle"}>{i === n - 1 ? "auj." : dateJour(jours[i])}</text>)}
            {q && <><line x1={X(vise!)} x2={X(vise!)} y1={haut - 10} y2={bas} stroke="#fff9" /><circle cx={X(vise!)} cy={Y(q[mesure])} r="6" fill={teinte} stroke="#1d1f22" strokeWidth="2" /></>}
          </svg>
          {posees.map(({ v, i, x, autres }) => (
            <div key={v.id} className="mini" style={{ left: x, top: Y(serie[i][mesure]) - 7 }}><Vignette v={v} />{autres > 0 && <span className="autres">+{autres}</span>}</div>
          ))}
          {q && (
            <div className="bulle" style={{ bottom: H - bas + 12, ...(vise! > n / 2 ? { right: W - X(vise!) + 14 } : { left: X(vise!) + 14 }) }}>
              <strong>{legende}</strong>
              {vise === n - 1 ? "Aujourd'hui" : dateJour(jours[vise!], { weekday: "long", day: "numeric", month: "long" })}
              {q.ventes > 0 && `, ${pluriel(q.ventes, "vente")}`}
              {duJour.slice(0, 8).map((v) => <div key={v.id} className="sortie"><span>{v.titre}</span><b>{v.vues ? court(v.vues) : "–"}</b></div>)}
            </div>
          )}
        </>
      )}
    </div>
  );
}
