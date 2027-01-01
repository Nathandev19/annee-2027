import { CONSTELLATIONS, GLYPHES, Profil, SENS_ANNEE } from "@/lib/astro";

const COURT = ["J", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N", "D"];
export const MOIS_LONGS = [
  "janvier", "février", "mars", "avril", "mai", "juin",
  "juillet", "août", "septembre", "octobre", "novembre", "décembre",
];
const ORDRE = ["Bélier", "Taureau", "Gémeaux", "Cancer", "Lion", "Vierge", "Balance", "Scorpion", "Sagittaire", "Capricorne", "Verseau", "Poissons"];

// Ordre de la grille d'accueil (année civile) et dates approximatives de chaque signe.
export const SIGNES_PERIODES: [string, string][] = [
  ["Bélier", "21 mars – 19 avr."], ["Taureau", "20 avr. – 20 mai"], ["Gémeaux", "21 mai – 20 juin"],
  ["Cancer", "21 juin – 22 juil."], ["Lion", "23 juil. – 22 août"], ["Vierge", "23 août – 22 sept."],
  ["Balance", "23 sept. – 22 oct."], ["Scorpion", "23 oct. – 21 nov."], ["Sagittaire", "22 nov. – 21 déc."],
  ["Capricorne", "22 déc. – 19 janv."], ["Verseau", "20 janv. – 18 févr."], ["Poissons", "19 févr. – 20 mars"],
];

export function classeElement(element: string): string {
  return { Feu: "el-feu", Terre: "el-terre", Air: "el-air", Eau: "el-eau" }[element] ?? "";
}

// Roue du zodiaque dessinée en SVG. Le secteur du signe est rempli à l'encre d'accent.
export function Roue({ signe, centre, petite }: { signe?: string; centre?: string; petite?: boolean }) {
  const c = 150;
  const R = 146, r1 = 108, r2 = 70;
  const pt = (rayon: number, deg: number) => {
    const a = ((180 + deg) * Math.PI) / 180; // Bélier à gauche, sens inverse des aiguilles
    return [c + rayon * Math.cos(a), c - rayon * Math.sin(a)];
  };
  const idx = signe ? ORDRE.indexOf(signe) : -1;
  const secteur = (i: number) => {
    const [a1, a2] = [i * 30, (i + 1) * 30];
    const [x1, y1] = pt(R, a1), [x2, y2] = pt(R, a2), [x3, y3] = pt(r1, a2), [x4, y4] = pt(r1, a1);
    return `M${x1},${y1} A${R},${R} 0 0 0 ${x2},${y2} L${x3},${y3} A${r1},${r1} 0 0 1 ${x4},${y4} Z`;
  };
  return (
    <svg viewBox="0 0 300 300" className={`roue${petite ? " roue-petite" : ""}`} aria-hidden>
      {idx >= 0 && <path d={secteur(idx)} fill="var(--accent)" />}
      <circle cx={c} cy={c} r={R} fill="none" stroke="var(--encre)" strokeWidth="1.2" />
      <circle cx={c} cy={c} r={r1} fill="none" stroke="var(--encre)" strokeWidth="1" />
      <circle cx={c} cy={c} r={r2} fill="none" stroke="var(--encre)" strokeWidth=".8" />
      {Array.from({ length: 12 }, (_, i) => {
        const [x1, y1] = pt(r2, i * 30), [x2, y2] = pt(R, i * 30);
        return <line key={i} x1={x1} y1={y1} x2={x2} y2={y2} stroke="var(--encre)" strokeWidth=".8" />;
      })}
      {Array.from({ length: 36 }, (_, i) => {
        const [x1, y1] = pt(r2, i * 10), [x2, y2] = pt(r2 + 6, i * 10);
        return <line key={i} x1={x1} y1={y1} x2={x2} y2={y2} stroke="var(--encre)" strokeWidth=".6" />;
      })}
      {ORDRE.map((s, i) => {
        const [x, y] = pt((R + r1) / 2, i * 30 + 15);
        return (
          <text key={s} x={x} y={y} textAnchor="middle" dominantBaseline="central" fontSize="19"
            fill={i === idx ? "var(--papier)" : "var(--encre)"} style={{ fontFamily: "'Apple Symbols','Segoe UI Symbol',serif" }}>
            {GLYPHES[s]}
          </text>
        );
      })}
      {centre && (
        <text x={c} y={c} textAnchor="middle" dominantBaseline="central" fontSize="64" fill="var(--encre)"
          style={{ fontFamily: "var(--f-titre), serif" }}>
          {centre}
        </text>
      )}
    </svg>
  );
}

export function Fiche({ p }: { p: Profil }) {
  return (
    <div className="fiche">
      <div>
        <div className="fiche-leg">Signe</div>
        <div className="fiche-val"><span className="glyphe">{GLYPHES[p.signe.nom]}</span> {p.signe.nom}</div>
        <div className="fiche-sous">Gouverné par {p.signe.planete}</div>
      </div>
      <div>
        <div className="fiche-leg">Année personnelle 2027</div>
        <div className="fiche-val accent">{p.anneePersonnelle}</div>
        <div className="fiche-sous">Ton chiffre de l'année</div>
      </div>
      <div>
        <div className="fiche-leg">Chemin de vie</div>
        <div className="fiche-val">{p.cheminDeVie}</div>
        <div className="fiche-sous">Calculé sur ta date complète</div>
      </div>
      <div>
        <div className="fiche-leg">Élément</div>
        <div className="fiche-val">{p.signe.element}</div>
        <div className="fiche-sous">Chiffres fétiches : {p.chiffres.join(", ")}</div>
      </div>
    </div>
  );
}

// cle : rang du mois clé (0 à 11), signalé par un losange sous la courbe même s'il n'est pas le plus intense.
export function Courbe({ energies, cle }: { energies: number[]; cle?: number }) {
  const max = Math.max(...energies);
  return (
    <div role="img" aria-label="Ton énergie mois par mois en 2027">
      <div className="courbe">
        {energies.map((e, i) => (
          <div className={`barre-col${e === max ? " sommet" : ""}`} key={i}>
            <div className="barre" style={{ height: `${e * 20}%` }} />
          </div>
        ))}
      </div>
      <div className="barre-mois">
        {energies.map((e, i) => (
          <span key={i} className={`${e === max ? "sommet" : ""}${i === cle ? " mois-cle" : ""}`}>{COURT[i]}</span>
        ))}
      </div>
    </div>
  );
}

export function Niveau({ n }: { n: number }) {
  return (
    <span className="niveau" aria-label={`Énergie ${n} sur 5`}>
      {Array.from({ length: 5 }, (_, i) => <i key={i} className={i < n ? "plein" : ""} />)}
    </span>
  );
}

export function Cadenas() {
  return (
    <svg width="16" height="18" viewBox="0 0 16 18" aria-hidden>
      <rect x="1" y="8" width="14" height="9.5" fill="none" stroke="currentColor" strokeWidth="1.4" />
      <path d="M4 8V5.5a4 4 0 0 1 8 0V8" fill="none" stroke="currentColor" strokeWidth="1.4" />
    </svg>
  );
}

export function meilleursMois(energies: number[]): string[] {
  const max = Math.max(...energies);
  return energies.flatMap((e, i) => (e === max ? [MOIS_LONGS[i]] : []));
}

export function listeFr(x: string[]): string {
  return x.length <= 1 ? x.join("") : `${x.slice(0, -1).join(", ")} et ${x[x.length - 1]}`;
}

// Constellation du signe : étoiles de tailles différentes reliées par des traits fins.
export function Constellation({ signe, taille = 220 }: { signe: string; taille?: number }) {
  const c = CONSTELLATIONS[signe];
  if (!c) return null;
  return (
    <svg viewBox="-6 -6 112 112" width={taille} height={taille} className="constellation" aria-hidden>
      {c.l.map(([a, b], i) => (
        <line key={i} x1={c.e[a][0]} y1={c.e[a][1]} x2={c.e[b][0]} y2={c.e[b][1]} stroke="var(--or)" strokeWidth=".5" opacity=".7" />
      ))}
      {c.e.map(([x, y, e], i) => (
        <g key={i}>
          {e === 3 && <circle cx={x} cy={y} r="5" fill="var(--or)" opacity=".15" />}
          <circle cx={x} cy={y} r={0.9 + e * 0.75} fill="var(--etoile)" />
        </g>
      ))}
    </svg>
  );
}

function Coins() {
  const d = "M2 16 V2 H16 M2 2 L9 9";
  return (
    <>
      {[0, 90, 180, 270].map((r) => (
        <svg key={r} className="coin" viewBox="0 0 18 18" style={{ transform: `rotate(${r}deg)` }} aria-hidden>
          <path d={d} fill="none" stroke="var(--or)" strokeWidth="1" />
        </svg>
      ))}
    </>
  );
}

// La « carte 2027 » : format carte de tarot, pensée pour être capturée et partagée.
export function CarteAnnee({ p }: { p: Profil }) {
  return (
    <div className="carte-annee">
      <Coins />
      <div className="carte-haut">{p.prenom ? `${p.prenom} · 2027` : "2027"}</div>
      <Constellation signe={p.signe.nom} taille={190} />
      <div className="carte-signe">{GLYPHES[p.signe.nom]} {p.signe.nom}</div>
      <div className="carte-chiffre">{p.anneePersonnelle}</div>
      <div className="carte-bas">{SENS_ANNEE[p.anneePersonnelle].split(" : ")[0]}</div>
    </div>
  );
}

// Variante de la carte pour le résultat : le mois clé en grand, c'est la réponse que la personne est venue chercher.
export function CarteMois({ p, mois, moisDe }: { p: Profil; mois: string; moisDe: string }) {
  return (
    <div className="carte-annee carte-mois">
      <Coins />
      <div className="carte-haut">{p.prenom ? `${p.prenom} · 2027` : "2027"}</div>
      <Constellation signe={p.signe.nom} taille={104} />
      <div className="carte-signe">{GLYPHES[p.signe.nom]} {p.signe.nom}</div>
      <div className="carte-nom-mois">{mois}</div>
      <div className="carte-bas">Ton {moisDe}</div>
    </div>
  );
}

// Fond étoilé fixe, généré une fois (même ciel pour tout le monde).
export function Ciel() {
  let g = 7;
  const alea = () => ((g = (g * 16807) % 2147483647) / 2147483647);
  const etoiles = Array.from({ length: 140 }, () => [alea() * 100, alea() * 100, alea() < 0.08 ? 1.3 : 0.4 + alea() * 0.5, 0.25 + alea() * 0.6]);
  return (
    <svg className="ciel" viewBox="0 0 100 100" preserveAspectRatio="xMidYMid slice" aria-hidden>
      {etoiles.map(([x, y, r, o], i) => (
        <circle key={i} cx={x} cy={y} r={r / 6} fill="#fff" opacity={o} />
      ))}
    </svg>
  );
}
