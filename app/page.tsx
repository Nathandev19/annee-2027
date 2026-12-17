import Link from "next/link";
import exemple from "@/content/exemple.json";
import { LEGAL, PRIX_AFFICHE } from "@/lib/config";
import Apercu from "./Apercu";
import { Roue } from "./Composants";

export default async function Accueil({
  searchParams,
}: {
  searchParams: Promise<{ erreur?: string; annule?: string }>;
}) {
  const { erreur, annule } = await searchParams;
  const ex = exemple.contenu;
  return (
    <main className="page">
      <div className="marque">
        <strong>Ton année 2027</strong>
        <Link href="/exemple">Voir un exemple</Link>
      </div>

      <section className="hero">
        <h1>
          Ton année 2027, calculée à partir de ta date de naissance.
        </h1>
        <p>Ton chiffre de l'année et ta courbe d'énergie mois par mois. L'aperçu est gratuit, le rapport complet coûte {PRIX_AFFICHE}.</p>
      </section>

      <Apercu prix={PRIX_AFFICHE} erreur={erreur} annule={!!annule} />

      <section className="bloc">
        <h2>Ce qu'il y a dans le rapport</h2>
        <ul className="listes">
          <li>Ton année personnelle 2027 et ce qu'elle change pour toi</li>
          <li>Chaque mois : son ambiance, ton niveau d'énergie, un conseil à appliquer</li>
          <li>Amour, argent et travail, énergie</li>
          <li>Tes 5 dates clés, ton mot de l'année, tes chiffres fétiches</li>
          <li>Une lettre de fin, à relire en décembre</li>
        </ul>
      </section>

      <section className="bloc">
        <h2>Un extrait</h2>
        <p className="petit">Le rapport de Léa, Poissons, née le 14 mars 2001 (personnage fictif).</p>
        <div className="extrait el-eau">
          <Roue signe="Poissons" centre="1" petite />
          <h3 className="centre">{ex.titre}</h3>
          <p className="centre" style={{ fontStyle: "italic" }}>{ex.accroche}</p>
          <p>{ex.introduction.split("\n\n")[0]}</p>
        </div>
        <p>
          <Link href="/exemple">Lire le rapport de Léa en entier</Link>
        </p>
      </section>

      <footer>
        <span>Divertissement fondé sur l'astrologie et la numérologie.</span>
        <Link href="/mentions-legales">Mentions légales</Link>
        <Link href="/cgv">CGV</Link>
        <a href={`mailto:${LEGAL.email}`}>Contact</a>
      </footer>
    </main>
  );
}
