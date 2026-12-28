import type { Rapport } from "@/lib/report";
import { profilDepuis } from "@/lib/astro";
import { classeElement, Courbe, Fiche, listeFr, meilleursMois, Niveau, Roue } from "./Composants";

function Paragraphes({ texte }: { texte: string }) {
  return (
    <>
      {texte.split(/\n\s*\n/).map((p, i) => (
        <p key={i}>{p}</p>
      ))}
    </>
  );
}

const SAISONS = ["Hiver", "Printemps", "Été", "Automne"];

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
  const energies = contenu.mois.map((m) => m.energie);
  const [jj, mm, aaaa] = [dateNaissance.slice(8, 10), dateNaissance.slice(5, 7), dateNaissance.slice(0, 4)];
  return (
    <article className={`rapport ${classeElement(p.signe.element)}`}>
      <header className="couverture">
        <p className="petit">2027 · {prenom} · né·e le {jj}/{mm}/{aaaa}</p>
        <Roue signe={p.signe.nom} centre={String(p.anneePersonnelle)} />
        <h1>{contenu.titre}</h1>
        <p className="accroche">{contenu.accroche}</p>
      </header>

      <Fiche p={p} />

      <section className="lettrine"><Paragraphes texte={contenu.introduction} /></section>

      {contenu.moisCle && (
        <section className="section">
          <p className="etiquette">Ton {contenu.moisCle.nom} · {contenu.moisCle.mois}</p>
          <h2>{contenu.moisCle.titre}</h2>
          <h3>D'ici là</h3>
          <Paragraphes texte={contenu.moisCle.avant} />
          <h3>Pendant ce mois</h3>
          <p className="encadre">Ta date à retenir : <strong>{contenu.moisCle.date}</strong></p>
          <Paragraphes texte={contenu.moisCle.pendant} />
          <h3>Ensuite</h3>
          <Paragraphes texte={contenu.moisCle.apres} />
        </section>
      )}

      <section className="section">
        <div className="chiffre-geant">{p.anneePersonnelle}</div>
        <h2>Ton année personnelle {p.anneePersonnelle}</h2>
        <Paragraphes texte={contenu.anneePersonnelle} />
      </section>

      <div className="deux-col">
        <div>
          <div className="petit">Ton mot de l'année</div>
          <div className="mot-annee">{contenu.motDeLAnnee}</div>
        </div>
        <div>
          <div className="petit">Tes chiffres fétiches</div>
          <div className="chiffres">{p.chiffres.join("  ")}</div>
        </div>
      </div>

      <section className="section">
        <h2>Ton énergie, mois par mois</h2>
        <Courbe energies={energies} />
        <p className="petit" style={{ marginTop: 10 }}>Tes mois forts : <strong className="accent">{listeFr(meilleursMois(energies))}</strong>.</p>
      </section>

      <section className="section">
        <h2>Tes douze mois</h2>
        {contenu.mois.map((m, i) => (
          <div key={m.mois}>
            {i % 3 === 0 && <p className="saison">{SAISONS[i / 3]}</p>}
            <div className="mois-bloc">
              <div className="tete">
                <span>{m.mois}</span>
                <Niveau n={m.energie} />
              </div>
              <h3>{m.titre}</h3>
              <p>{m.texte}</p>
              <p className="conseil">{m.conseil}</p>
            </div>
          </div>
        ))}
      </section>

      <section className="section"><h2>Amour</h2><Paragraphes texte={contenu.amour} /></section>
      <section className="section"><h2>Argent et travail</h2><Paragraphes texte={contenu.argent} /></section>
      <section className="section"><h2>Énergie</h2><Paragraphes texte={contenu.energie} /></section>

      <section className="section">
        <h2>Tes 5 dates clés</h2>
        <table className="dates">
          <tbody>
            {contenu.datesCles.map((d) => (
              <tr key={d.date}>
                <td>{d.date}</td>
                <td>{d.pourquoi}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>

      <div className="deux-col listes">
        <div>
          <h3>À laisser en 2026</h3>
          <ul>{contenu.aLacher.map((x) => <li key={x}>{x}</li>)}</ul>
        </div>
        <div>
          <h3>À oser en 2027</h3>
          <ul>{contenu.aOser.map((x) => <li key={x}>{x}</li>)}</ul>
        </div>
      </div>

      <section className="section lettre">
        <Paragraphes texte={contenu.messageFinal} />
      </section>

      <p className="mention">
        Contenu de divertissement fondé sur l'astrologie et la numérologie. Il ne remplace aucun avis médical,
        juridique ou financier.
      </p>
    </article>
  );
}
