import Link from "next/link";
import exemple from "@/content/exemple.json";
import { PRIX_AFFICHE } from "@/lib/config";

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
        <div className="sur-titre">Horoscope personnalisé · 2027</div>
        <h1>Que te réserve vraiment 2027&nbsp;?</h1>
        <p>
          Ton signe, ta numérologie et ton année personnelle réunis dans un rapport écrit pour toi : tes 12 mois,
          l'amour, l'argent, ton énergie et tes 5 dates clés.
        </p>
        <a href="#commande" className="bouton">Découvrir mon année 2027</a>
        <p className="petit">Reçu en 2 minutes · {PRIX_AFFICHE} · paiement sécurisé</p>
      </section>

      <section className="carte">
        <ul className="liste-avantages">
          <li>Ton année personnelle 2027 calculée à partir de ta date de naissance</li>
          <li>Tes 12 mois détaillés avec ton niveau d'énergie et un conseil concret</li>
          <li>Amour, argent et travail, énergie et bien-être</li>
          <li>Tes 5 dates clés, ton mot de l'année et tes chiffres porte-bonheur</li>
          <li>Ta page reste accessible, et tu peux l'enregistrer en PDF</li>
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
        <p className="centre"><Link href="/exemple">Lire le rapport complet de Léa</Link></p>
      </section>

      <section id="commande" className="carte">
        <h2 className="centre">Reçois ton année 2027</h2>
        {erreur && (
          <p className="erreur">
            {erreur === "date" ? "La date de naissance n'est pas valide." : "Merci de remplir tous les champs et de cocher la case."}
          </p>
        )}
        {annule && <p className="petit centre">Paiement annulé. Tu peux reprendre quand tu veux.</p>}
        <form className="commande" action="/api/checkout" method="post">
          <label>Ton prénom<input type="text" name="prenom" required maxLength={40} /></label>
          <label>Ta date de naissance<input type="date" name="date_naissance" required min="1920-01-01" max="2020-12-31" /></label>
          <label>Ton email (pour recevoir ton rapport)<input type="email" name="email" required /></label>
          <label className="case">
            <input type="checkbox" name="accord" required />
            <span>
              J'accepte les <Link href="/cgv">conditions générales de vente</Link>. Je demande la livraison immédiate de mon
              rapport et je renonce à mon droit de rétractation dès sa livraison.
            </span>
          </label>
          <button className="bouton" type="submit">Mon année 2027 · {PRIX_AFFICHE}</button>
          <p className="petit centre">Paiement par carte, Apple Pay ou Google Pay via Stripe.</p>
        </form>
      </section>

      <footer>
        Divertissement fondé sur l'astrologie et la numérologie. · <Link href="/mentions-legales">Mentions légales</Link> ·{" "}
        <Link href="/cgv">CGV</Link>
      </footer>
    </main>
  );
}
