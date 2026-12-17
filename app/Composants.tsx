import { GLYPHES, Profil } from "@/lib/astro";

const COURT = ["Jan", "Fév", "Mar", "Avr", "Mai", "Juin", "Juil", "Août", "Sep", "Oct", "Nov", "Déc"];
export const MOIS_LONGS = [
  "janvier", "février", "mars", "avril", "mai", "juin",
  "juillet", "août", "septembre", "octobre", "novembre", "décembre",
];

export function Sceau({ signe }: { signe: string }) {
  return (
    <div className="sceau" aria-hidden>
      <span>{GLYPHES[signe] ?? "✦"}</span>
    </div>
  );
}

export function Tuiles({ p }: { p: Profil }) {
  return (
    <div className="tuiles">
      <div className="tuile">
        <div className="tuile-val glyphe">{GLYPHES[p.signe.nom]}</div>
        <div className="tuile-nom">{p.signe.nom}</div>
        <div className="tuile-leg">Ton signe</div>
      </div>
      <div className="tuile">
        <div className="tuile-val">{p.anneePersonnelle}</div>
        <div className="tuile-nom">Année personnelle</div>
        <div className="tuile-leg">Ton chiffre de 2027</div>
      </div>
      <div className="tuile">
        <div className="tuile-val">{p.cheminDeVie}</div>
        <div className="tuile-nom">Chemin de vie</div>
        <div className="tuile-leg">Ta mission</div>
      </div>
      <div className="tuile">
        <div className="tuile-val petit-val">{p.signe.element}</div>
        <div className="tuile-nom">{p.signe.planete}</div>
        <div className="tuile-leg">Élément · planète</div>
      </div>
    </div>
  );
}

export function Courbe({ energies }: { energies: number[] }) {
  const max = Math.max(...energies);
  return (
    <div className="courbe" role="img" aria-label="Ton énergie mois par mois en 2027">
      {energies.map((e, i) => (
        <div className={`barre-col${e === max ? " sommet" : ""}`} key={i}>
          <div className="barre" style={{ height: `${e * 20}%` }}>
            {e === max && <span className="barre-etoile">✦</span>}
          </div>
          <div className="barre-mois">{COURT[i]}</div>
        </div>
      ))}
    </div>
  );
}

export function meilleursMois(energies: number[]): string[] {
  const max = Math.max(...energies);
  return energies.flatMap((e, i) => (e === max ? [MOIS_LONGS[i]] : []));
}

export function listeFr(x: string[]): string {
  return x.length <= 1 ? x.join("") : `${x.slice(0, -1).join(", ")} et ${x[x.length - 1]}`;
}
