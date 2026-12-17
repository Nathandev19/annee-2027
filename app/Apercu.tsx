"use client";
import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { moisDe2027, profilDepuis, Profil, SENS_ANNEE } from "@/lib/astro";
import { Cadenas, classeElement, Courbe, Fiche, listeFr, meilleursMois, MOIS_LONGS, Niveau, Roue } from "./Composants";

const CLE = "annee2027-profil";
const FAUX_TEXTE = "Une conversation change ta façon de voir un projet, et cette fois tu ne laisses pas passer le moment.";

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
    if (!nom) return setProbleme("Il manque ton prénom.");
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
      <form className="formulaire commande" onSubmit={voir}>
        <label>
          Ton prénom
          <input type="text" value={prenom} onChange={(e) => setPrenom(e.target.value)} maxLength={40} autoComplete="given-name" />
        </label>
        <label>
          Ta date de naissance
          <input type="date" value={date} onChange={(e) => setDate(e.target.value)} min="1920-01-01" max="2020-12-31" />
        </label>
        {probleme && <p className="erreur">{probleme}</p>}
        <button className="bouton" type="submit">{profil ? "Recalculer" : "Calculer mon année"}</button>
        <p className="petit">Gratuit, sans email. Le résultat s'affiche juste en dessous.</p>
      </form>

      {profil && (
        <div ref={refApercu} className={`apercu ${classeElement(profil.signe.element)}`} style={{ scrollMarginTop: 12 }}>
          <div className="section">
            <Roue signe={profil.signe.nom} centre={String(profil.anneePersonnelle)} />
            <h2>
              {profil.prenom}, tu entres dans une <span className="nowrap">année {profil.anneePersonnelle}.</span>
            </h2>
            <p>{SENS_ANNEE[profil.anneePersonnelle]}</p>
            <Fiche p={profil} />
          </div>

          <div className="section">
            <h3>Ton énergie en 2027</h3>
            <Courbe energies={energies} />
            <p className="petit" style={{ marginTop: 10 }}>
              Tes mois forts : <strong className="accent">{listeFr(sommets)}</strong>. Plus calmes : {listeFr(calmes)}.
            </p>
          </div>

          <div className="section">
            <h3>Tes 12 mois</h3>
            {mois.slice(0, 4).map((m, i) => (
              <div className="ligne-mois" key={m.numero}>
                <div className="nom">{MOIS_LONGS[i]}</div>
                <div>
                  <h4>{m.theme}</h4> <Niveau n={m.energie} />
                </div>
                <p className="floute" aria-hidden>{FAUX_TEXTE}</p>
              </div>
            ))}
            <p className="verrou">
              <Cadenas />
              Et huit autres mois, l'amour, l'argent, tes 5 dates clés et ton mot de l'année, dans le rapport complet.
            </p>
          </div>

          <div id="commande" className="formulaire">
            <h3>Le rapport complet de {profil.prenom}</h3>
            <p className="petit">
              Écrit à partir de ton signe et de tes chiffres : chaque mois avec un conseil concret, l'amour, l'argent et le
              travail, ton énergie, tes dates clés. Prêt en 2 minutes, envoyé par email, à garder en PDF.
            </p>
            {erreur && (
              <p className="erreur">
                {erreur === "date" ? "La date de naissance n'est pas valide." : "Il manque ton email, ou la case n'est pas cochée."}
              </p>
            )}
            {annule && <p className="petit">Paiement annulé. Ton aperçu est resté là, tu peux reprendre quand tu veux.</p>}
            <form className="commande" action="/api/checkout" method="post" onSubmit={() => setEnvoi(true)}>
              <input type="hidden" name="prenom" value={profil.prenom} />
              <input type="hidden" name="date_naissance" value={profil.dateNaissance} />
              <label>
                Ton email
                <input type="email" name="email" required autoComplete="email" />
              </label>
              <label className="case">
                <input type="checkbox" name="accord" required />
                <span>
                  J'accepte les <Link href="/cgv">CGV</Link> et je veux recevoir mon rapport tout de suite, ce qui met fin à mon
                  droit de rétractation.
                </span>
              </label>
              <button className="bouton bouton-large bouton-accent" type="submit" disabled={envoi}>
                {envoi ? "Ouverture du paiement…" : `Recevoir mon rapport, ${prix.replace(" ", "\u00a0")}`}
              </button>
              <p className="petit centre">Paiement Stripe : carte, Apple Pay ou Google Pay.</p>
            </form>
          </div>
        </div>
      )}
    </>
  );
}
