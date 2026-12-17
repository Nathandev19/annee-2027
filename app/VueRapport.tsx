import type { Rapport } from "@/lib/report";
import { profilDepuis } from "@/lib/astro";

function Paragraphes({ texte }: { texte: string }) {
  return (
    <>
      {texte.split(/\n\s*\n/).map((p, i) => (
        <p key={i}>{p}</p>
      ))}
    </>
  );
}

export default function VueRapport({
  prenom,
  dateNaissance,
  contenu,
}: {
  prenom: string;
  dateNaissance: string;
  contenu: Rapport;
}) {
  const p = profilDepuis(prenom, dateNaissance);
  return (
    <article>
      <header className="centre">
        <div className="sur-titre">Ton année 2027 · {prenom}</div>
        <h1 style={{ fontSize: "clamp(36px, 8vw, 58px)", marginTop: 12 }}>{contenu.titre}</h1>
        <p className="conseil" style={{ fontSize: 19 }}>{contenu.accroche}</p>
        <div>
          <span className="badge">{p.signe.nom}</span>
          <span className="badge">Élément {p.signe.element}</span>
          <span className="badge">Chemin de vie {p.cheminDeVie}</span>
          <span className="badge">Année personnelle {p.anneePersonnelle}</span>
        </div>
      </header>

      <section className="carte"><Paragraphes texte={contenu.introduction} /></section>

      <section>
        <h2>Ton année personnelle {p.anneePersonnelle}</h2>
        <Paragraphes texte={contenu.anneePersonnelle} />
        <p className="petit">
          Mot de l'année : <strong style={{ color: "var(--or)" }}>{contenu.motDeLAnnee}</strong> · Chiffres porte-bonheur :{" "}
          {p.chiffres.join(", ")}
        </p>
      </section>

      <section>
        <h2>Ton année, mois par mois</h2>
        {contenu.mois.map((m) => (
          <div className="mois" key={m.mois}>
            <div className="etoiles">
              {m.mois.toUpperCase()} · {"★".repeat(m.energie)}
              {"☆".repeat(5 - m.energie)}
            </div>
            <h3>{m.titre}</h3>
            <p>{m.texte}</p>
            <p className="conseil">→ {m.conseil}</p>
          </div>
        ))}
      </section>

      <section className="carte"><h2>Amour</h2><Paragraphes texte={contenu.amour} /></section>
      <section className="carte"><h2>Argent et travail</h2><Paragraphes texte={contenu.argent} /></section>
      <section className="carte"><h2>Énergie et bien-être</h2><Paragraphes texte={contenu.energie} /></section>

      <section>
        <h2>Tes 5 dates clés</h2>
        {contenu.datesCles.map((d) => (
          <p key={d.date}>
            <strong style={{ color: "var(--or)" }}>{d.date}</strong> : {d.pourquoi}
          </p>
        ))}
      </section>

      <section className="grille-2">
        <div className="carte">
          <h3>À laisser en 2026</h3>
          <ul>{contenu.aLacher.map((x) => <li key={x}>{x}</li>)}</ul>
        </div>
        <div className="carte">
          <h3>À oser en 2027</h3>
          <ul>{contenu.aOser.map((x) => <li key={x}>{x}</li>)}</ul>
        </div>
      </section>

      <section className="carte" style={{ fontFamily: "var(--f-titre)", fontSize: 21 }}>
        <Paragraphes texte={contenu.messageFinal} />
      </section>

      <p className="petit centre">
        Contenu de divertissement fondé sur l'astrologie et la numérologie. Il ne remplace aucun avis médical,
        juridique ou financier.
      </p>
    </article>
  );
}
