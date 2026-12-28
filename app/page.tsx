import Link from "next/link";
import exemple from "@/content/exemple.json";
import { LEGAL, PRIX_AFFICHE } from "@/lib/config";
import { profilDepuis } from "@/lib/astro";
import Parcours from "./Parcours";
import { CarteMois, SIGNES_PERIODES } from "./Composants";

// ?signe=scorpion (lien de la série TikTok) : l'accueil s'adresse directement à ce signe.
const sansAccent = (t: string) => t.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().trim();
function signeDepuisLien(v?: string): string | undefined {
  if (!v) return undefined;
  return SIGNES_PERIODES.find(([nom]) => sansAccent(nom) === sansAccent(v))?.[0];
}
// Jours restants avant le 1er janvier 2027, heure de Paris (0 une fois l'année commencée).
function joursAvant2027(): number {
  const auj = new Intl.DateTimeFormat("en-CA", { timeZone: "Europe/Paris" }).format(new Date());
  return Math.round((Date.UTC(2027, 0, 1) - Date.parse(auj)) / 86400000);
}
const LEA = profilDepuis("Léa", exemple.dateNaissance);

const FAQ = [
  ["C'est quoi, exactement ?", "Un rapport personnel sur ton année 2027, écrit à partir de ton signe et de ta numérologie : ton mois de l'amour, tes 12 mois, l'argent, tes dates clés. C'est un divertissement, à lire comme un horoscope très détaillé."],
  ["C'est un abonnement ?", `Non. Tu paies une seule fois ${PRIX_AFFICHE}, et le rapport est à toi.`],
  ["Je le reçois quand ?", "Environ 2 minutes après le paiement, directement à l'écran et par email. Tu peux l'enregistrer en PDF."],
  ["Et si je ne le reçois pas ?", `Écris à ${LEGAL.email} : on le renvoie, ou on te rembourse.`],
];

export default async function Accueil({
  searchParams,
}: {
  searchParams: Promise<{ erreur?: string; annule?: string; signe?: string }>;
}) {
  const { erreur, annule, signe: signeLien } = await searchParams;
  const signe = signeDepuisLien(signeLien);
  const avant2027 = joursAvant2027();
  const ex = exemple.contenu;
  return (
    <main className="page">
        <div className="marque">
          <strong>Ton année 2027</strong>
          <Link href="/exemple">Voir un exemple</Link>
        </div>

        <section className="hero centre">
          <p className="offert">Ton mois de l'amour 2027 offert</p>
          <h1>{signe ? <><span className="accent-or">{signe}</span>, quel est ton mois de l'amour en 2027&nbsp;?</> : <>Ton mois de l'<span className="accent-or">amour</span> en 2027</>}</h1>
          <p>{signe ? "Lis ton portrait, puis donne ta date de naissance pour avoir ton mois. Sans payer ni laisser d'email." : "Touche ton signe pour lire ton portrait, puis trouve ton mois. Sans payer ni laisser d'email."}</p>
        </section>

        <Parcours prix={PRIX_AFFICHE} erreur={erreur} annule={!!annule} signeInitial={signe}
          compte={avant2027 > 1 ? `2027 commence dans ${avant2027} jours` : avant2027 === 1 ? "2027 commence demain" : undefined} />

        <section className="bloc decouvrir">
          <h2>Ce que tu découvres</h2>
          <div className="apercu-gratuit">
            <div className="apercu-carte" aria-hidden>
              <CarteMois p={LEA} mois={exemple.contenu.moisCle.mois} moisDe={exemple.contenu.moisCle.nom} />
            </div>
            <div>
              <p className="etiquette">Gratuit, tout de suite</p>
              <ul className="inclus">
                <li>Le portrait 2027 de ton signe</li>
                <li>Ton mois de l'amour et ce qu'il annonce</li>
                <li>Ta carte à capturer</li>
                <li>Ton chiffre de l'année</li>
                <li>Ta courbe d'énergie sur 12 mois</li>
              </ul>
              <p className="etiquette">Rapport complet · {PRIX_AFFICHE}</p>
              <ul className="inclus">
                <li>Quoi faire pendant ton mois de l'amour, avant et après</li>
                <li>Tes 12 mois en détail, avec un conseil chaque mois</li>
                <li>Amour, argent, travail, et tes 5 dates clés</li>
                <li>En 2 minutes, par email et en PDF</li>
              </ul>
            </div>
          </div>
        </section>

        <section className="bloc extrait-lea">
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
          <h2>Comment c'est calculé</h2>
          <p>
            Ton signe vient de ton jour de naissance. Ton chemin de vie et ton année personnelle se calculent en additionnant les
            chiffres de ta date de naissance, selon la numérologie classique. Chaque mois de 2027 a ensuite son propre chiffre, qui
            donne sa couleur et ton niveau d'énergie. Ton mois de l'amour est celui dont le chiffre parle le plus du cœur ou des liens. Dans le portrait offert, les dates viennent du passage réel des planètes en 2027. Le rapport est écrit à partir de tout ça, pour toi.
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

        <section className="centre relance">
          <h2>À toi de trouver ton mois</h2>
          <a href="#parcours" className="bouton bouton-large">Choisir mon signe</a>
          <p className="reassurance">Aperçu gratuit · 1 minute · sans inscription</p>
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
