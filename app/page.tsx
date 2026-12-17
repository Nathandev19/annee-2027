import Link from "next/link";
import exemple from "@/content/exemple.json";
import { LEGAL, PRIX_AFFICHE } from "@/lib/config";
import Parcours from "./Parcours";
import { Roue } from "./Composants";

const FAQ = [
  ["C'est quoi, exactement ?", "Un rapport personnel sur ton année 2027, écrit à partir de ton signe et de ta numérologie : tes 12 mois, l'amour, l'argent, tes dates clés. C'est un divertissement, à lire comme un horoscope très détaillé."],
  ["C'est un abonnement ?", `Non. Tu paies une seule fois ${PRIX_AFFICHE}, et le rapport est à toi.`],
  ["Je le reçois quand ?", "Environ 2 minutes après le paiement, directement à l'écran et par email. Tu peux l'enregistrer en PDF."],
  ["Et si je ne le reçois pas ?", `Écris à ${LEGAL.email} : on le renvoie, ou on te rembourse.`],
];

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

        <section className="hero centre">
          <Roue petite />
          <h1>Que te réserve 2027&nbsp;?</h1>
          <p>Ton signe et ta date de naissance révèlent ton chiffre de l'année, tes mois forts et ton mois clé.</p>
        </section>

        <Parcours prix={PRIX_AFFICHE} erreur={erreur} annule={!!annule} />

        <section className="bloc">
          <h2>Comment c'est calculé</h2>
          <p>
            Ton signe vient de ton jour de naissance. Ton chemin de vie et ton année personnelle se calculent en additionnant les
            chiffres de ta date de naissance, selon la numérologie classique. Chaque mois de 2027 a ensuite son propre chiffre, qui
            donne sa couleur et ton niveau d'énergie. Le rapport est écrit à partir de tout ça, pour toi.
          </p>
        </section>

        <section className="bloc">
          <h2>Un extrait</h2>
          <p className="petit">Le rapport de Léa, Poissons, née le 14 mars 2001 (personnage fictif).</p>
          <div className="extrait">
            <h3>{ex.titre}</h3>
            <p style={{ fontStyle: "italic" }}>{ex.accroche}</p>
            <p>{ex.introduction.split("\n\n")[0]}</p>
          </div>
          <p>
            <Link href="/exemple">Lire le rapport de Léa en entier</Link>
          </p>
        </section>

        <section className="bloc">
          <h2>Questions</h2>
          {FAQ.map(([q, r]) => (
            <details key={q} className="faq">
              <summary>{q}</summary>
              <p>{r}</p>
            </details>
          ))}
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
