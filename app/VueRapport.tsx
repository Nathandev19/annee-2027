import type { Rapport } from "@/lib/report";
import { profilDepuis } from "@/lib/astro";
import { Courbe, listeFr, meilleursMois, Sceau, Tuiles } from "./Composants";

function Paragraphes({ texte }: { texte: string }) {
  return (
    <>
      {texte.split(/\n\s*\n/).map((p, i) => (
        <p key={i}>{p}</p>
      ))}
    </>
  );
}

const SAISONS = ["L'hiver", "Le printemps", "L'été", "L'automne"];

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
  return (
    <article className="rapport">
      <header className="couverture centre">
        <div className="sur-titre">Ton année 2027 · {prenom}</div>
        <Sceau signe={p.signe.nom} />
        <h1 className="grand-titre">{contenu.titre}</h1>
        <p className="conseil grand">{contenu.accroche}</p>
      </header>

      <Tuiles p={p} />

      <section className="carte lettrine"><Paragraphes texte={contenu.introduction} /></section>

      <section className="carte carte-or">
        <div className="chiffre-geant">{p.anneePersonnelle}</div>
        <h2 className="centre">Ton année personnelle {p.anneePersonnelle}</h2>
        <Paragraphes texte={contenu.anneePersonnelle} />
      </section>

      <section className="grille-2">
        <div className="carte centre">
          <div className="etiquette">Ton mot de l'année</div>
          <div className="mot-annee">{contenu.motDeLAnnee}</div>
        </div>
        <div className="carte centre">
          <div className="etiquette">Tes chiffres porte-bonheur</div>
          <div className="chiffres">
            {p.chiffres.map((c) => (
              <span key={c}>{c}</span>
            ))}
          </div>
        </div>
      </section>

      <section className="carte">
        <h2>Ta courbe d'énergie</h2>
        <Courbe energies={energies} />
        <p className="petit">Tes sommets : <strong className="or">{listeFr(meilleursMois(energies))}</strong>.</p>
      </section>

      <section>
        <h2 className="centre">Ton année, mois par mois</h2>
        {contenu.mois.map((m, i) => (
          <div key={m.mois}>
            {i % 3 === 0 && <div className="saison">{SAISONS[i / 3]}</div>}
            <div className="carte mois-carte">
              <div className="mois-entete">
                <span className="mois-num">{String(i + 1).padStart(2, "0")}</span>
                <span className="etoiles">
                  {m.mois.toUpperCase()} · {"★".repeat(m.energie)}
                  {"☆".repeat(5 - m.energie)}
                </span>
              </div>
              <h3>{m.titre}</h3>
              <p>{m.texte}</p>
              <p className="conseil-boite">✦ {m.conseil}</p>
            </div>
          </div>
        ))}
      </section>

      <section className="carte"><h2>♡ Amour</h2><Paragraphes texte={contenu.amour} /></section>
      <section className="carte"><h2>◈ Argent et travail</h2><Paragraphes texte={contenu.argent} /></section>
      <section className="carte"><h2>☼ Énergie et bien-être</h2><Paragraphes texte={contenu.energie} /></section>

      <section className="carte">
        <h2>Tes 5 dates clés</h2>
        <ol className="frise">
          {contenu.datesCles.map((d) => (
            <li key={d.date}>
              <strong className="or">{d.date}</strong>
              <span>{d.pourquoi}</span>
            </li>
          ))}
        </ol>
      </section>

      <section className="grille-2">
        <div className="carte">
          <h3>À laisser en 2026</h3>
          <ul className="liste-croix">{contenu.aLacher.map((x) => <li key={x}>{x}</li>)}</ul>
        </div>
        <div className="carte">
          <h3>À oser en 2027</h3>
          <ul className="liste-avantages">{contenu.aOser.map((x) => <li key={x}>{x}</li>)}</ul>
        </div>
      </section>

      <section className="carte lettre">
        <div className="etiquette centre">Une lettre pour toi</div>
        <Paragraphes texte={contenu.messageFinal} />
      </section>

      <p className="petit centre">
        Contenu de divertissement fondé sur l'astrologie et la numérologie. Il ne remplace aucun avis médical,
        juridique ou financier.
      </p>
    </article>
  );
}
