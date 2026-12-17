"use client";
import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { moisDe2027, profilDepuis, Profil, SENS_ANNEE } from "@/lib/astro";
import { Courbe, listeFr, meilleursMois, MOIS_LONGS, Sceau, Tuiles } from "./Composants";

const CLE = "annee2027-profil";
const FAUX_TEXTE =
  "Ce mois-ci, une conversation change ta façon de voir un projet. Tu sens que le moment approche et cette fois tu ne laisses pas passer l'occasion.";

export default function Apercu({ prix, erreur, annule }: { prix: string; erreur?: string; annule?: boolean }) {
  const [prenom, setPrenom] = useState("");
  const [date, setDate] = useState("");
  const [profil, setProfil] = useState<Profil | null>(null);
  const [probleme, setProbleme] = useState("");
  const [envoi, setEnvoi] = useState(false);
  const refApercu = useRef<HTMLDivElement>(null);

  // On retrouve l'aperçu si la personne revient (paiement annulé, retour arrière).
  useEffect(() => {
    try {
      const s = JSON.parse(localStorage.getItem(CLE) ?? "null");
      if (s?.prenom && s?.date) {
        setPrenom(s.prenom);
        setDate(s.date);
        if (annule || erreur) setProfil(profilDepuis(s.prenom, s.date));
      }
    } catch {}
  }, [annule, erreur]);

  useEffect(() => {
    if (profil) refApercu.current?.scrollIntoView({ behavior: "smooth", block: "start" });
  }, [profil]);

  function voir(e: React.FormEvent) {
    e.preventDefault();
    const nom = prenom.trim();
    if (!nom) return setProbleme("Écris ton prénom.");
    try {
      const p = profilDepuis(nom, date);
      setProbleme("");
      setProfil(p);
      localStorage.setItem(CLE, JSON.stringify({ prenom: nom, date }));
    } catch {
      setProbleme("Cette date de naissance n'est pas valide.");
    }
  }

  const mois = profil ? moisDe2027(profil.dateNaissance) : [];
  const energies = mois.map((m) => m.energie);
  const sommets = meilleursMois(energies);
  const min = Math.min(...energies);
  const calmes = energies.flatMap((e, i) => (e === min ? [MOIS_LONGS[i]] : []));

  return (
    <>
      <form className="carte carte-or commande" onSubmit={voir}>
        <div className="etape">Aperçu gratuit et immédiat</div>
        <label>
          Ton prénom
          <input type="text" value={prenom} onChange={(e) => setPrenom(e.target.value)} maxLength={40} autoComplete="given-name" placeholder="Ex. Léa" />
        </label>
        <label>
          Ta date de naissance
          <input type="date" value={date} onChange={(e) => setDate(e.target.value)} min="1920-01-01" max="2020-12-31" />
        </label>
        {probleme && <p className="erreur">{probleme}</p>}
        <button className="bouton" type="submit">{profil ? "Mettre à jour mon aperçu" : "Voir mon aperçu gratuit"}</button>
        <p className="petit centre">Sans email, sans paiement.</p>
      </form>

      {profil && (
        <div ref={refApercu} id="apercu" className="apercu">
          <div className="centre">
            <div className="sur-titre">Ton aperçu 2027 · {profil.prenom}</div>
            <Sceau signe={profil.signe.nom} />
            <h2 className="grand-titre">
              {profil.prenom}, 2027 est <span className="nowrap">ton année {profil.anneePersonnelle}</span>
            </h2>
            <p className="conseil grand">{SENS_ANNEE[profil.anneePersonnelle]}</p>
          </div>

          <Tuiles p={profil} />

          <section className="carte">
            <h3>Ta courbe d'énergie 2027</h3>
            <Courbe energies={energies} />
            <p className="petit">
              Tes sommets : <strong className="or">{listeFr(sommets)}</strong>. À ménager : {listeFr(calmes)}.
            </p>
          </section>

          <section className="carte verrou-zone">
            <h3>Tes 12 mois</h3>
            {mois.slice(0, 4).map((m, i) => (
              <div className="mois" key={m.numero}>
                <div className="etoiles">
                  {MOIS_LONGS[i].toUpperCase()} · {"★".repeat(m.energie)}
                  {"☆".repeat(5 - m.energie)}
                </div>
                <h4>{m.theme}</h4>
                <p className="floute" aria-hidden>{FAUX_TEXTE}</p>
              </div>
            ))}
            <div className="verrou">
              <div className="cadenas">🔒</div>
              <p>
                <strong>Ton rapport complet t'attend</strong>
                <br />
                Le détail de tes 12 mois, l'amour, l'argent, tes 5 dates clés, ton mot de l'année et ta lettre des étoiles.
              </p>
            </div>
          </section>

          <section id="commande" className="carte carte-or">
            <h2 className="centre">Débloque ton année 2027</h2>
            <ul className="liste-avantages">
              <li>Tes 12 mois détaillés, avec un conseil concret chaque mois</li>
              <li>Amour, argent et travail, énergie</li>
              <li>Tes 5 dates clés et ton mot de l'année</li>
              <li>Écrit pour toi, prêt en 2 minutes, à garder en PDF</li>
            </ul>
            {erreur && (
              <p className="erreur">
                {erreur === "date" ? "La date de naissance n'est pas valide." : "Merci de remplir ton email et de cocher la case."}
              </p>
            )}
            {annule && <p className="petit centre">Paiement annulé. Ton aperçu est toujours là, tu peux reprendre quand tu veux.</p>}
            <form className="commande" action="/api/checkout" method="post" onSubmit={() => setEnvoi(true)}>
              <input type="hidden" name="prenom" value={profil.prenom} />
              <input type="hidden" name="date_naissance" value={profil.dateNaissance} />
              <label>
                Ton email (pour recevoir ton rapport)
                <input type="email" name="email" required autoComplete="email" placeholder="toi@exemple.fr" />
              </label>
              <label className="case">
                <input type="checkbox" name="accord" required />
                <span>
                  J'accepte les <Link href="/cgv">CGV</Link> et je demande la livraison immédiate de mon rapport, en renonçant à
                  mon droit de rétractation dès sa livraison.
                </span>
              </label>
              <button className="bouton bouton-large" type="submit" disabled={envoi}>
                {envoi ? "Redirection vers le paiement…" : `Débloquer mon rapport · ${prix.replace(" ", "\u00a0")}`}
              </button>
              <p className="petit centre">Paiement sécurisé par Stripe · Carte, Apple Pay, Google Pay</p>
            </form>
          </section>
        </div>
      )}
    </>
  );
}
