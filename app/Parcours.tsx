"use client";
import Link from "next/link";
import { useEffect, useState } from "react";
import { ENVIES, Envie, GLYPHES, moisCle, moisDe2027, profilDepuis, Profil, SENS_ANNEE, SITUATIONS, Situation } from "@/lib/astro";
import { PORTRAITS } from "@/lib/portraits";
import { idVisiteur, suivre } from "@/lib/suivi-client";
import exemple from "@/content/exemple.json";
import { Cadenas, CarteAnnee, classeElement, Constellation, Courbe, Fiche, listeFr, meilleursMois, MOIS_LONGS, Niveau, SIGNES_PERIODES } from "./Composants";

const CLE = "annee2027-parcours";
// Progression en cours, gardée pour l'onglet : un aller-retour sur /exemple ne fait pas tout recommencer.
const CLE_EN_COURS = "annee2027-en-cours";
const FAUX_TEXTE = "Une conversation change ta façon de voir un projet, et cette fois tu ne laisses pas passer le moment.";
// Nom de chaque écran dans le suivi du trafic (/admin). L'écran 6 (calcul) est automatique.
const NOMS_SUIVI: Record<number, string> = { 0: "accueil", 1: "prenom", 2: "date", 3: "signe", 4: "envie", 5: "coeur", 7: "apercu" };
const ETAPES_CALCUL = ["Ton signe solaire", "Ton chemin de vie", "Ton année personnelle 2027", "Tes 12 mois personnels", "Ton mois clé"];

type Etat = { prenom: string; date: string; envie?: Envie; situation?: Situation };

// "14032001" -> "14 / 03 / 2001" pendant la frappe (clavier numérique, pas de calendrier à faire défiler).
function formaterDate(brut: string): string {
  const c = brut.replace(/\D/g, "").slice(0, 8);
  return [c.slice(0, 2), c.slice(2, 4), c.slice(4)].filter(Boolean).join(" / ");
}
function dateIso(texte: string): string {
  const c = texte.replace(/\D/g, "");
  return c.length === 8 ? `${c.slice(4)}-${c.slice(2, 4)}-${c.slice(0, 2)}` : "";
}

export default function Parcours({ prix, erreur, annule, signeInitial, compte }: { prix: string; erreur?: string; annule?: boolean; signeInitial?: string; compte?: string }) {
  const [etape, setEtape] = useState(0);
  const [etat, setEtat] = useState<Etat>({ prenom: "", date: "" });
  const [choisi, setChoisi] = useState(signeInitial ?? "");
  const [grille, setGrille] = useState(!signeInitial);
  const [dateTexte, setDateTexte] = useState("");
  const [profil, setProfil] = useState<Profil | null>(null);
  const [probleme, setProbleme] = useState("");
  const [calcul, setCalcul] = useState(0);
  const [envoi, setEnvoi] = useState(false);

  // Retour en arrière (ex. après « Voir un exemple ») : on reprend là où on en était.
  const [restaure, setRestaure] = useState(false);
  useEffect(() => {
    if (annule || erreur) return setRestaure(true);
    try {
      const s = JSON.parse(sessionStorage.getItem(CLE_EN_COURS) ?? "null");
      if (s && s.etape > 0) {
        setEtat(s.etat);
        setChoisi(s.choisi ?? "");
        setDateTexte(s.dateTexte ?? "");
        let e = Math.min(s.etape, 7);
        if (e >= 3) {
          try { setProfil(profilDepuis(s.etat.prenom, s.etat.date)); } catch { e = 2; }
        }
        setEtape(e === 6 ? 7 : e);
      } else if (s?.choisi && !s.grille && !signeInitial) {
        setChoisi(s.choisi);
        setGrille(false);
      }
    } catch {}
    setRestaure(true);
  }, []); // eslint-disable-line react-hooks/exhaustive-deps

  useEffect(() => {
    if (!restaure) return;
    try {
      sessionStorage.setItem(CLE_EN_COURS, JSON.stringify({ etape, etat, choisi, dateTexte, grille }));
    } catch {}
  }, [restaure, etape, etat, choisi, dateTexte, grille]);

  // Retour depuis Stripe (annulé ou erreur) : on réaffiche directement le résultat.
  useEffect(() => {
    if (!annule && !erreur) return;
    try {
      const s: Etat | null = JSON.parse(localStorage.getItem(CLE) ?? "null");
      if (s?.prenom && s?.date) {
        setEtat(s);
        setProfil(profilDepuis(s.prenom, s.date));
        setEtape(7);
      }
    } catch {}
  }, [annule, erreur]);

  useEffect(() => {
    if (etape !== 6) return;
    setCalcul(0);
    const t = setInterval(() => setCalcul((c) => c + 1), 650);
    const fin = setTimeout(() => setEtape(7), 650 * (ETAPES_CALCUL.length + 1));
    return () => { clearInterval(t); clearTimeout(fin); };
  }, [etape]);

  useEffect(() => {
    if (NOMS_SUIVI[etape]) suivre(NOMS_SUIVI[etape]);
  }, [etape]);

  // Le portrait gratuit s'affiche sur l'accueil même, sans changer d'écran.
  const portrait = etape === 0 && !grille ? PORTRAITS[choisi] : undefined;
  useEffect(() => {
    if (portrait) suivre("portrait");
  }, [portrait]);

  useEffect(() => {
    if (annule) suivre("annule");
  }, [annule]);

  useEffect(() => {
    if (etape > 0) document.getElementById("parcours")?.scrollIntoView({ behavior: "smooth", block: "start" });
    if (etape === 7) localStorage.setItem(CLE, JSON.stringify(etat));
  }, [etape]); // eslint-disable-line react-hooks/exhaustive-deps

  function choisirSigne(nom: string) {
    setChoisi(nom);
    setGrille(false);
    document.getElementById("parcours")?.scrollIntoView({ behavior: "smooth", block: "start" });
  }

  function suivant(e?: React.FormEvent) {
    e?.preventDefault();
    if (etape === 1) {
      if (!etat.prenom.trim()) return setProbleme("Il manque ton prénom.");
      setEtat({ ...etat, prenom: etat.prenom.trim() });
    }
    if (etape === 2) {
      const iso = dateIso(dateTexte);
      try {
        setProfil(profilDepuis(etat.prenom, iso));
        setEtat({ ...etat, date: iso });
      } catch {
        return setProbleme("Écris ta date comme ça : 14 / 03 / 2001.");
      }
    }
    setProbleme("");
    setEtape(etape + 1);
  }

  const progression = Math.min(etape, 6) / 6;
  const el = profil ? classeElement(profil.signe.element) : "";

  return (
    <div id="parcours" className={`parcours ${el}`} data-etape={etape}>
      {etape >= 1 && etape <= 6 && (
        <div className="progression" aria-hidden>
          <div style={{ width: `${progression * 100}%` }} />
        </div>
      )}

      {etape === 0 && (
        <div className="ecran centre">
          {portrait && (
            <>
              <article className="portrait" key={choisi}>
                <header>
                  <span className="portrait-glyphe" aria-hidden>{GLYPHES[choisi]}</span>
                  <div>
                    <h2>{choisi} en 2027</h2>
                    <p className="etiquette">Ton portrait offert</p>
                  </div>
                </header>
                <p className="portrait-phrase">«&nbsp;{portrait.phrase}&nbsp;»</p>
                <h3>Ce que 2027 change pour toi</h3>
                <p>{portrait.annee}</p>
                <h3>Ton piège</h3>
                <p>{portrait.piege}</p>
                <h3>À noter dans ton agenda</h3>
                <p>{portrait.date}</p>
              </article>
              <p className="portrait-suite">Ce portrait vaut pour tous les {choisi}. Ta date de naissance donne <strong>ton année à toi</strong>&nbsp;: ton chiffre, tes mois forts et ton <span className="accent-or">mois clé</span>.</p>
              <button className="bouton bouton-large" onClick={() => setEtape(1)}>Voir mon année à moi</button>
              <p className="reassurance">Gratuit · 1 minute · sans inscription</p>
              <button className="lien" onClick={() => setGrille(true)}>Voir un autre signe</button>
            </>
          )}
          {grille && (
            <>
              <div className="signes">
                {SIGNES_PERIODES.map(([nom, periode]) => (
                  <button key={nom} className={`signe-btn${choisi === nom ? " actif" : ""}`}
                    onClick={() => choisirSigne(nom)}>
                    <span className="signe-glyphe">{GLYPHES[nom]}</span>
                    <span className="signe-nom">{nom}</span>
                    <span className="signe-dates">{periode}</span>
                  </button>
                ))}
              </div>
              <button className="lien" onClick={() => { setChoisi(""); setEtape(1); }}>Je ne connais pas mon signe</button>
              {compte && <p className="reassurance">{compte}</p>}
            </>
          )}
        </div>
      )}

      {etape === 1 && (
        <form className="ecran" onSubmit={suivant}>
          <h2>{choisi ? <>{choisi}, comment tu t'appelles&nbsp;?</> : <>Comment tu t'appelles&nbsp;?</>}</h2>
          <input type="text" value={etat.prenom} autoFocus maxLength={40} autoComplete="given-name" placeholder="Ton prénom"
            onChange={(e) => setEtat({ ...etat, prenom: e.target.value })} />
          <p className="indice">Il sera écrit sur ta <span className="accent-or">carte 2027</span>, à garder ou à partager.</p>
          {probleme && <p className="erreur">{probleme}</p>}
          <button className="bouton bouton-large" type="submit">Continuer</button>
        </form>
      )}

      {etape === 2 && (
        <form className="ecran" onSubmit={suivant}>
          <h2>{etat.prenom}, quelle est ta date de naissance&nbsp;?</h2>
          <p className="indice">C'est elle qui donne ton <span className="accent-or">chiffre de l'année</span>, celui qui colore tes 12 mois. Pas d'inscription.</p>
          <input type="text" inputMode="numeric" autoComplete="bday" autoFocus placeholder="JJ / MM / AAAA" value={dateTexte}
            aria-label="Date de naissance, jour mois année" onChange={(e) => setDateTexte(formaterDate(e.target.value))} />
          {probleme && <p className="erreur">{probleme}</p>}
          <button className="bouton bouton-large" type="submit">Continuer</button>
        </form>
      )}

      {etape === 3 && profil && (
        <div className="ecran centre">
          <Constellation signe={profil.signe.nom} taille={200} />
          <h2>Tu es {profil.signe.nom}</h2>
          {choisi && choisi !== profil.signe.nom && (
            <p className="petit">Ta date de naissance te place en {profil.signe.nom}, pas en {choisi}. On part sur le bon signe.</p>
          )}
          <p>
            Signe {profil.signe.element === "Eau" || profil.signe.element === "Air" ? "d'" : "de "}
            {profil.signe.element}, gouverné par {profil.signe.planete}. Ton chemin de vie est le {profil.cheminDeVie}.
          </p>
          <p className="indice">Ton chiffre de l'année est calculé. Encore <strong>2 questions</strong> pour trouver ton <span className="accent-or">mois clé</span>.</p>
          <button className="bouton bouton-large" onClick={() => suivant()}>Voir la suite</button>
        </div>
      )}

      {etape === 4 && (
        <div className="ecran">
          <h2>Qu'est-ce que tu veux le plus en 2027&nbsp;?</h2>
          <p className="indice">On cherche ton <span className="accent-or">mois clé</span> pour ça, et ton rapport mettra l'accent dessus.</p>
          <div className="choix">
            {(Object.keys(ENVIES) as Envie[]).map((k) => (
              <button key={k} className={`choix-btn${etat.envie === k ? " actif" : ""}`}
                onClick={() => { setEtat({ ...etat, envie: k }); setEtape(5); }}>
                {ENVIES[k].label}
              </button>
            ))}
          </div>
        </div>
      )}

      {etape === 5 && (
        <div className="ecran">
          <h2>Et côté cœur, aujourd'hui&nbsp;?</h2>
          <p className="indice">Dernière question, pour adapter la partie amour.</p>
          <div className="choix">
            {(Object.keys(SITUATIONS) as Situation[]).map((k) => (
              <button key={k} className={`choix-btn${etat.situation === k ? " actif" : ""}`}
                onClick={() => { setEtat({ ...etat, situation: k }); setEtape(6); }}>
                {SITUATIONS[k]}
              </button>
            ))}
          </div>
        </div>
      )}

      {etape === 6 && (
        <div className="ecran">
          <h2>Calcul de ton année…</h2>
          <ul className="calcul">
            {ETAPES_CALCUL.map((t, i) => (
              <li key={t} className={i < calcul ? "fait" : i === calcul ? "encours" : ""}>{t}</li>
            ))}
          </ul>
          <p className="indice">Ta carte 2027 arrive…</p>
        </div>
      )}

      {etape === 7 && profil && <Resultat profil={profil} etat={etat} prix={prix} erreur={erreur} annule={annule} envoi={envoi} setEnvoi={setEnvoi} />}
    </div>
  );
}

function Resultat({ profil, etat, prix, erreur, annule, envoi, setEnvoi }: {
  profil: Profil; etat: Etat; prix: string; erreur?: string; annule?: boolean; envoi: boolean; setEnvoi: (b: boolean) => void;
}) {
  const mois = moisDe2027(profil.dateNaissance);
  const energies = mois.map((m) => m.energie);
  const min = Math.min(...energies);
  const calmes = energies.flatMap((e, i) => (e === min ? [MOIS_LONGS[i]] : []));
  const [visiteur, setVisiteur] = useState("");
  useEffect(() => setVisiteur(idVisiteur()), []);
  const [email, setEmail] = useState("");
  const cle = etat.envie ? moisCle(profil.dateNaissance, etat.envie) : null;
  // Barre d'achat collée en bas tant que l'offre n'est pas à l'écran (mobile).
  const [offreVisible, setOffreVisible] = useState(true);
  useEffect(() => {
    const cible = document.getElementById("commande");
    if (!cible || !("IntersectionObserver" in window)) return;
    const o = new IntersectionObserver(([e]) => setOffreVisible(e.isIntersecting || e.boundingClientRect.top < 0), { threshold: 0.05 });
    o.observe(cible);
    return () => o.disconnect();
  }, []);
  return (
    <div className="resultat">
      <p className="etiquette centre">Ta carte 2027 est prête</p>
      <CarteAnnee p={profil} />
      <p className="petit centre">Fais une capture de ta carte, c'est cadeau.</p>

      <div className="section">
        <h2>{profil.prenom}, 2027 est ton <span className="nowrap">année {profil.anneePersonnelle}.</span></h2>
        <p>{SENS_ANNEE[profil.anneePersonnelle]}</p>
        {cle && etat.envie && (
          <p className="encadre">
            Pour {ENVIES[etat.envie].mots}, ton mois clé en 2027 est <strong>{cle}</strong>. Ton rapport t'explique quoi y faire.
          </p>
        )}
        <Fiche p={profil} />
      </div>

      <div className="section">
        <h3>Ton énergie en 2027</h3>
        <Courbe energies={energies} />
        <p className="petit" style={{ marginTop: 10 }}>
          Tes mois forts : <strong className="accent">{listeFr(meilleursMois(energies))}</strong>. Plus calmes : {listeFr(calmes)}.
        </p>
      </div>

      <div className="section">
        <h3>Tes 12 mois</h3>
        {mois.slice(0, 3).map((m, i) => (
          <div className="ligne-mois" key={m.numero}>
            <div className="nom">{MOIS_LONGS[i]}</div>
            <div>
              <h4>{m.theme}</h4> <Niveau n={m.energie} />
            </div>
            <p className="floute" aria-hidden>{FAUX_TEXTE}</p>
          </div>
        ))}
        {mois.slice(3).map((m, i) => (
          <div className="ligne-mois verrouille" key={m.numero}>
            <div className="nom">{MOIS_LONGS[i + 3]}</div>
            <div><span className="floute" aria-hidden>{m.theme}</span> <Cadenas /></div>
          </div>
        ))}
        <div className="teasers">
          <div>
            <div className="fiche-leg">Ton mot de l'année</div>
            <div className="mot-cache" aria-hidden>Mot secret</div>
          </div>
          <div>
            <div className="fiche-leg">Ta date la plus forte</div>
            <div className="mot-cache" aria-hidden>Date clé</div>
          </div>
        </div>
        <p className="verrou">
          <Cadenas />
          Tes 12 mois en détail, l'amour, l'argent, tes 5 dates clés, 3 choses à oser et ton mot de l'année sont dans ton rapport.
        </p>
      </div>

      <PagesRapport />

      <div id="commande" className="offre">
        <h3>{profil.prenom}, débloque ton année <span className="accent-or">complète</span></h3>
        <ul className="inclus">
          <li>Tes 12 mois, avec un conseil concret chaque mois</li>
          <li>{etat.situation === "couple" ? "Ton couple en 2027" : "L'amour en 2027"}, l'argent et le travail, ton énergie</li>
          {cle && etat.envie && <li>Ce qu'il faut faire en <strong>{cle}</strong>, ton mois clé</li>}
          <li>Tes 5 dates clés, 3 choses à oser, 3 à lâcher et ton mot de l'année</li>
          <li>Prêt en 2 minutes, envoyé par email, à garder en PDF</li>
        </ul>
        {erreur && (
          <p className="erreur">{erreur === "date" ? "La date de naissance n'est pas valide." : "Il manque ton email, ou la case n'est pas cochée."}</p>
        )}
        {annule && <p className="petit">Paiement annulé. Tout est resté là, tu peux reprendre quand tu veux.</p>}
        <form className="commande" action="/api/checkout" method="post" onSubmit={() => { setEnvoi(true); suivre("paiement"); }}>
          <input type="hidden" name="prenom" value={profil.prenom} />
          <input type="hidden" name="date_naissance" value={profil.dateNaissance} />
          <input type="hidden" name="envie" value={etat.envie ?? ""} />
          <input type="hidden" name="situation" value={etat.situation ?? ""} />
          <input type="hidden" name="visiteur" value={visiteur} />
          <label>
            Ton email, pour recevoir ton rapport
            <input type="email" name="email" required autoComplete="email" inputMode="email" placeholder="toi@exemple.fr"
              value={email} onChange={(e) => setEmail(e.target.value)} />
          </label>
          <label className="case">
            <input type="checkbox" name="accord" required />
            <span>
              J'accepte les <Link href="/cgv">CGV</Link> et je veux recevoir mon rapport tout de suite, ce qui met fin à mon droit de rétractation.
            </span>
          </label>
          <button className="bouton bouton-large" type="submit" disabled={envoi}>
            {envoi ? "Ouverture du paiement…" : `Recevoir mon rapport · ${prix.replace(" ", "\u00a0")}`}
          </button>
          <p className="petit centre confiance"><Cadenas /> Paiement sécurisé par Stripe · une seule fois, sans abonnement</p>
          <p className="petit centre">Carte, Apple Pay ou Google Pay. Pas reçu ? On le renvoie ou on te rembourse.</p>
        </form>
      </div>

      <Cadeau profil={profil} etat={etat} visiteur={visiteur} email={email} setEmail={setEmail} />

      {!offreVisible && (
        <div className="barre-achat">
          <button className="bouton bouton-large" onClick={() => document.getElementById("commande")?.scrollIntoView({ behavior: "smooth", block: "start" })}>
            Débloquer mon année · {prix.replace(" ", "\u00a0")}
          </button>
        </div>
      )}
    </div>
  );
}

// Trois vraies pages du rapport d'exemple (Léa), pour montrer ce qu'on achète.
function PagesRapport() {
  const c = exemple.contenu;
  const m = c.mois[2];
  return (
    <div className="section">
      <h3>À quoi ressemble ton rapport</h3>
      <p className="petit">De vraies pages, tirées du rapport de Léa (exemple). Le tien est écrit pour toi.</p>
      <div className="pages-rapport">
        <div className="page-rapport">
          <div className="page-tete">{m.mois} · énergie {m.energie}/5</div>
          <h4>{m.titre}</h4>
          <p>{m.texte}</p>
          <p className="page-conseil">{m.conseil}</p>
        </div>
        <div className="page-rapport">
          <div className="page-tete">Amour</div>
          <p>{c.amour.split(/\n\s*\n/)[0]}</p>
        </div>
        <div className="page-rapport">
          <div className="page-tete">Tes 5 dates clés</div>
          {c.datesCles.slice(0, 3).map((d) => (
            <p key={d.date}><strong>{d.date}</strong> · {d.pourquoi}</p>
          ))}
          <p className="page-floute" aria-hidden>Et deux autres dates, plus loin dans l'année.</p>
        </div>
      </div>
      <p className="petit"><Link href="/exemple">Lire le rapport de Léa en entier</Link></p>
    </div>
  );
}

// Cadeau : l'aperçu par email (et l'adresse gardée pour les relances), pour ceux qui n'achètent pas tout de suite.
function Cadeau({ profil, etat, visiteur, email, setEmail }: {
  profil: Profil; etat: Etat; visiteur: string; email: string; setEmail: (s: string) => void;
}) {
  const [statut, setStatut] = useState<"" | "envoi" | "ok" | "erreur">("");
  async function envoyer(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setStatut("envoi");
    try {
      const r = await fetch("/api/cadeau", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, prenom: profil.prenom, date: profil.dateNaissance, envie: etat.envie ?? "", visiteur, accord: true }),
      });
      setStatut(r.ok ? "ok" : "erreur");
    } catch {
      setStatut("erreur");
    }
  }
  if (statut === "ok") {
    return (
      <div className="cadeau centre">
        <p className="etiquette">C'est envoyé</p>
        <p>Ton aperçu 2027 arrive dans ta boîte mail. Pense à regarder dans les promotions ou les spams.</p>
      </div>
    );
  }
  return (
    <form className="cadeau commande" onSubmit={envoyer}>
      <p className="etiquette centre">Pas maintenant&nbsp;?</p>
      <h3 className="centre">Reçois ta carte 2027 par email, c'est offert</h3>
      <p className="petit centre">Ton chiffre de l'année, tes mois forts et ton mois clé, à garder.</p>
      <input type="email" required autoComplete="email" inputMode="email" placeholder="toi@exemple.fr" aria-label="Ton email"
        value={email} onChange={(e) => setEmail(e.target.value)} />
      {statut === "erreur" && <p className="erreur">L'envoi n'a pas marché. Vérifie ton email et réessaie.</p>}
      <button className="bouton bouton-large bouton-second" type="submit" disabled={statut === "envoi"}>
        {statut === "envoi" ? "Envoi…" : "Recevoir mon aperçu gratuit"}
      </button>
      <p className="petit centre">En t'inscrivant, tu acceptes de recevoir quelques emails de Ton année 2027. Tu peux te désinscrire quand tu veux.</p>
    </form>
  );
}
