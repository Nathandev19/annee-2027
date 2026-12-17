import Link from "next/link";
import exemple from "@/content/exemple.json";
import { LEGAL, PRIX_AFFICHE } from "@/lib/config";
import Apercu from "./Apercu";

export default async function Accueil({
  searchParams,
}: {
  searchParams: Promise<{ erreur?: string; annule?: string }>;
}) {
  const { erreur, annule } = await searchParams;
  const ex = exemple.contenu;
  return (
    <main className="page">
      <section className="hero centre">
        <div className="sur-titre">Horoscope et numérologie · 2027</div>
        <h1>Que te réserve vraiment 2027&nbsp;?</h1>
        <p>Entre ta date de naissance et découvre gratuitement ton chiffre de l'année et ta courbe d'énergie, mois par mois.</p>
      </section>

      <Apercu prix={PRIX_AFFICHE} erreur={erreur} annule={!!annule} />

      <section className="carte">
        <h2 className="centre">Ce que contient ton rapport complet</h2>
        <ul className="liste-avantages">
          <li>Ton année personnelle 2027 calculée à partir de ta date de naissance</li>
          <li>Tes 12 mois détaillés avec ton niveau d'énergie et un conseil concret</li>
          <li>Amour, argent et travail, énergie et bien-être</li>
          <li>Tes 5 dates clés, ton mot de l'année et tes chiffres porte-bonheur</li>
          <li>Prêt en 2 minutes, envoyé par email, à garder en PDF · {PRIX_AFFICHE}</li>
        </ul>
      </section>

      <section>
        <h2 className="centre">Un extrait : l'année de Léa, Poissons</h2>
        <div className="carte flou">
          <h3>« {ex.titre} »</h3>
          <p className="conseil">{ex.accroche}</p>
          <p>{ex.introduction.split("\n\n")[0]}</p>
          <div className="mois">
            <div className="etoiles">MARS · ★★★★★</div>
            <h3>{ex.mois[2].titre}</h3>
            <p>{ex.mois[2].texte}</p>
          </div>
        </div>
        <p className="centre">
          <Link href="/exemple">Lire le rapport complet de Léa</Link>
        </p>
      </section>

      <footer>
        Divertissement fondé sur l'astrologie et la numérologie. · <Link href="/mentions-legales">Mentions légales</Link> ·{" "}
        <Link href="/cgv">CGV</Link> · <a href={`mailto:${LEGAL.email}`}>Contact</a>
      </footer>
    </main>
  );
}
