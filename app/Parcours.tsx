"use client";
import Link from "next/link";
import { useEffect, useState } from "react";
import { APPROCHES, Approche, ATTENTES, Attente, datesCles, ENVIES, Envie, GLYPHES, moisCle, moisCleCalcule, moisDe2027, profilDepuis, Profil, QUESTIONS_AMOUR, SENS_ANNEE, SITUATIONS, Situation } from "@/lib/astro";
import { EXTRAIT_DATE, FACON_D_AIMER, lectureMoisCle, promesses } from "@/lib/lectures";
import { lireAncre } from "@/lib/lien-offre";
import { PORTRAITS } from "@/lib/portraits";
import { idVisiteur, suivre } from "@/lib/suivi-client";
import exemple from "@/content/exemple.json";
import { Cadenas, CarteMois, classeElement, Constellation, Courbe, listeFr, meilleursMois, MOIS_LONGS, SIGNES_PERIODES } from "./Composants";

const CLE = "annee2027-parcours";
// Progression en cours, gardée pour l'onglet : un aller-retour sur /exemple ne fait pas tout recommencer.
const CLE_EN_COURS = "annee2027-en-cours-3";
// Relance programmée avec l'email gratuit : annulée si la personne achète.
const CLE_RELANCE = "annee2027-relance";
// Nom de chaque écran dans le suivi du trafic (/admin), compté quand l'écran s'affiche, pas quand on y répond. L'écran 7 (calcul) est automatique.
const NOMS_SUIVI: Record<number, string> = { 0: "accueil", 1: "date", 2: "signe", 3: "coeur", 4: "attente", 5: "approche", 6: "prenom_fin", 8: "apercu" };
const CALCUL = 7;
const APERCU = 8;
const ETAPES_CALCUL = ["Ton signe solaire", "Ton chemin de vie", "Ton année personnelle 2027", "Tes 12 mois personnels", "Ton mois de l'amour"];

type Etat = { prenom: string; date: string; envie?: Envie; situation?: Situation; attente?: Attente; approche?: Approche };

// "14032001" -> "14 / 03 / 2001" pendant la frappe (clavier numérique, pas de calendrier à faire défiler).
function formaterDate(brut: string): string {
  const c = brut.replace(/\D/g, "").slice(0, 8);
  return [c.slice(0, 2), c.slice(2, 4), c.slice(4)].filter(Boolean).join(" / ");
}
function dateIso(texte: string): string {
  const c = texte.replace(/\D/g, "");
  return c.length === 8 ? `${c.slice(4)}-${c.slice(2, 4)}-${c.slice(0, 2)}` : "";
}
// Le remplissage automatique du téléphone donne « 2001-03-14 » : on le remet dans l'ordre français.
function lireDate(brut: string): string {
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(brut.trim());
  return formaterDate(m ? m[3] + m[2] + m[1] : brut);
}
// Le prénom est facultatif jusqu'à l'achat : la phrase doit tenir sans lui.
function avecPrenom(prenom: string, phrase: string): string {
  return prenom ? `${prenom}, ${phrase}` : phrase[0].toUpperCase() + phrase.slice(1);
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
    // Lien d'un de nos emails : on rouvre l'offre directement.
    const lien = lireAncre(location.hash);
    if (lien) {
      const { relance, ...reponses } = lien;
      setEtat(reponses);
      setProfil(profilDepuis(lien.prenom, lien.date));
      setEtape(APERCU);
      try { if (relance) localStorage.setItem(CLE_RELANCE, relance); } catch {}
      history.replaceState(null, "", location.pathname + location.search);
      return setRestaure(true);
    }
    try {
      const s = JSON.parse(sessionStorage.getItem(CLE_EN_COURS) ?? "null");
      if (s && s.etape > 0) {
        setEtat(s.etat);
        setChoisi(s.choisi ?? "");
        setDateTexte(s.dateTexte ?? "");
        let e = Math.min(s.etape, APERCU);
        if (e >= 2) {
          try { setProfil(profilDepuis(s.etat.prenom, s.etat.date)); } catch { e = 1; }
        }
        setEtape(e === CALCUL ? APERCU : e);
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
      if (s?.date) {
        setEtat(s);
        setProfil(profilDepuis(s.prenom, s.date));
        setEtape(APERCU);
      }
    } catch {}
  }, [annule, erreur]);

  useEffect(() => {
    if (etape !== CALCUL) return;
    setCalcul(0);
    const t = setInterval(() => setCalcul((c) => c + 1), 650);
    const fin = setTimeout(() => setEtape(APERCU), 650 * (ETAPES_CALCUL.length + 1));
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
  }, [etape]);

  // Suit aussi un prénom donné après coup, au moment de commander.
  useEffect(() => {
    if (etape === APERCU) localStorage.setItem(CLE, JSON.stringify(etat));
  }, [etape, etat]);

  function choisirSigne(nom: string) {
    setChoisi(nom);
    setGrille(false);
    document.getElementById("parcours")?.scrollIntoView({ behavior: "smooth", block: "start" });
  }

  function suivant(e?: React.FormEvent) {
    e?.preventDefault();
    if (etape === 1) {
      const iso = dateIso(dateTexte);
      try {
        const p = profilDepuis(etat.prenom, iso);
        setProfil(p);
        setEtat({ ...etat, date: iso });
        // Le signe déjà touché sur l'accueil n'est pas répété : cet écran ne sert que s'il change ou s'il est inconnu.
        if (p.signe.nom === choisi) {
          setProbleme("");
          return setEtape(3);
        }
      } catch {
        return setProbleme("Écris ta date comme ça : 14 / 03 / 2001.");
      }
    }
    if (etape === 6 && !etat.prenom.trim()) return setProbleme("Écris ton prénom, ou passe cette étape.");
    if (etape === 6) return donnerPrenom(etat.prenom.trim());
    setProbleme("");
    setEtape(etape + 1);
  }

  function donnerPrenom(prenom: string) {
    if (!prenom) suivre("sans_prenom");
    setEtat({ ...etat, prenom });
    setProfil(profilDepuis(prenom, etat.date));
    setProbleme("");
    setEtape(CALCUL);
  }

  const progression = Math.min(etape, CALCUL) / CALCUL;
  const el = profil ? classeElement(profil.signe.element) : "";

  return (
    <div id="parcours" className={`parcours ${el}`} data-etape={etape}>
      {etape >= 1 && etape <= CALCUL && (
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
              </article>
              <p className="portrait-suite">Et ton <span className="accent-or">mois de l'amour</span> à toi&nbsp;? Il se calcule avec <strong>ta date de naissance</strong>.</p>
              <button className="bouton bouton-large" onClick={() => setEtape(1)}>Voir mon mois de l'amour</button>
              <p className="reassurance">Gratuit · 1 minute · sans inscription</p>
              {/* Après le bouton : sur un petit téléphone, cette date le poussait hors de l'écran. */}
              <div className="portrait">
                <h3>À noter, pour tous les {choisi}</h3>
                <p>{portrait.date}</p>
              </div>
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

      {/* La date d'abord : c'est elle qui donne ce qu'on vient de promettre. Le prénom ne sert qu'à signer la carte. */}
      {etape === 1 && (
        <form className="ecran" onSubmit={suivant}>
          <h2>{choisi ? <>{choisi}, quelle est ta date de naissance&nbsp;?</> : <>Quelle est ta date de naissance&nbsp;?</>}</h2>
          <p className="indice">Elle donne ton <span className="accent-or">mois de l'amour</span>. Pas besoin de l'heure ni du lieu.</p>
          <input type="text" className="champ-date" inputMode="numeric" autoComplete="bday" autoFocus placeholder="JJ / MM / AAAA" value={dateTexte}
            aria-label="Date de naissance, jour mois année" onChange={(e) => setDateTexte(lireDate(e.target.value))} />
          {probleme && <p className="erreur" role="alert">{probleme}</p>}
          <button className="bouton bouton-large" type="submit">Continuer</button>
          <p className="reassurance centre">Gratuit · sans inscription · sans email</p>
        </form>
      )}

      {etape === 2 && profil && (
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
          <p className="indice">Ton chiffre de l'année est calculé. Encore quelques questions avant ton <span className="accent-or">mois de l'amour</span>.</p>
          <button className="bouton bouton-large" onClick={() => suivant()}>Voir la suite</button>
        </div>
      )}

      {etape === 3 && (
        <Question titre="Côté cœur, tu en es où ?" indice="Pour adapter ce que tu vas lire."
          choix={(Object.keys(SITUATIONS) as Situation[]).map((k) => [k, SITUATIONS[k]])}
          // Les deux questions suivantes dépendent de cette réponse : on efface celles d'un passage précédent.
          onChoix={(k) => { setEtat({ prenom: etat.prenom, date: etat.date, envie: "amour", situation: k }); setEtape(4); }} />
      )}

      {etape === 4 && etat.situation && (
        <Question titre="Tu attends quoi de l'amour en 2027 ?" indice="Ton rapport y répondra directement."
          choix={QUESTIONS_AMOUR[etat.situation].attentes.map((k) => [k, ATTENTES[k].label])}
          onChoix={(k) => { setEtat({ ...etat, attente: k }); setEtape(5); }} />
      )}

      {etape === 5 && etat.situation && (
        <Question titre={QUESTIONS_AMOUR[etat.situation].approche.question} indice="Ta réponse change la lecture de ton mois."
          choix={QUESTIONS_AMOUR[etat.situation].approche.choix.map((k) => [k, APPROCHES[k].label])}
          onChoix={(k) => { setEtat({ ...etat, approche: k }); setEtape(6); }} />
      )}

      {etape === 6 && (
        <form className="ecran" onSubmit={suivant}>
          <h2>Quel prénom on écrit sur ta carte&nbsp;?</h2>
          <p className="indice">Ton <span className="accent-or">mois de l'amour</span> s'affiche juste après.</p>
          <input type="text" value={etat.prenom} autoFocus maxLength={40} autoComplete="given-name" placeholder="Ton prénom" aria-label="Ton prénom"
            onChange={(e) => setEtat({ ...etat, prenom: e.target.value })} />
          {probleme && <p className="erreur" role="alert">{probleme}</p>}
          <button className="bouton bouton-large" type="submit">Voir mon mois de l'amour</button>
          <button className="lien" type="button" onClick={() => donnerPrenom("")}>Passer, sans prénom</button>
        </form>
      )}

      {etape === CALCUL && (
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

      {etape === APERCU && profil && <Resultat profil={profil} etat={etat} setPrenom={(prenom) => setEtat({ ...etat, prenom })} prix={prix} erreur={erreur} annule={annule} envoi={envoi} setEnvoi={setEnvoi} />}
    </div>
  );
}

function Question<K extends string>({ titre, indice, choix, onChoix }: {
  titre: string; indice: string; choix: [K, string][]; onChoix: (k: K) => void;
}) {
  return (
    <div className="ecran">
      <h2>{titre.replace(" ?", "\u00a0?")}</h2>
      <p className="indice">{indice}</p>
      <div className="choix">
        {choix.map(([k, label]) => (
          <button key={k} className="choix-btn" onClick={() => onChoix(k)}>{label}</button>
        ))}
      </div>
    </div>
  );
}

function Resultat({ profil, etat, setPrenom, prix, erreur, annule, envoi, setEnvoi }: {
  profil: Profil; etat: Etat; setPrenom: (s: string) => void; prix: string; erreur?: string; annule?: boolean; envoi: boolean; setEnvoi: (b: boolean) => void;
}) {
  const mois = moisDe2027(profil.dateNaissance);
  const energies = mois.map((m) => m.energie);
  const min = Math.min(...energies);
  const calmes = energies.flatMap((e, i) => (e === min ? [MOIS_LONGS[i]] : []));
  const [visiteur, setVisiteur] = useState("");
  const [relance, setRelance] = useState("");
  useEffect(() => {
    setVisiteur(idVisiteur());
    try { setRelance(localStorage.getItem(CLE_RELANCE) ?? ""); } catch {}
  }, []);
  const [email, setEmail] = useState("");
  const [manque, setManque] = useState("");
  // Le bouton d'achat vient avant toute formalité : la case à cocher n'apparaît qu'après l'appui.
  const [commande, setCommande] = useState(!!annule || !!erreur);
  function ouvrirCommande() {
    suivre("bouton");
    setCommande(true);
  }
  const prixInsecable = prix.replace(" ", "\u00a0");
  const envie: Envie = etat.envie ?? "amour";
  const { moisDe } = ENVIES[envie];
  const cle = moisCle(profil.dateNaissance, envie);
  // On vient pour le mois de l'amour : c'est lui qu'on montre en premier, quelle que soit l'envie choisie ensuite.
  const amour = envie === "amour";
  const moisAmour = moisCle(profil.dateNaissance, "amour");
  const rangCle = moisCleCalcule(profil.dateNaissance, envie).numero - 1;
  // Barre d'achat : seulement après l'offre, une fois que la personne a pu la lire, et jamais par-dessus le cadeau.
  const [barre, setBarre] = useState(false);
  useEffect(() => {
    const offre = document.getElementById("commande");
    const cadeau = document.getElementById("cadeau");
    if (!offre || !cadeau) return;
    // On mesure à chaque défilement : un observateur ne dit rien quand un geste rapide saute par-dessus l'offre.
    let vue = false;
    const mesurer = () => {
      const o = offre.getBoundingClientRect();
      const achat = document.getElementById("achat")!.getBoundingClientRect();
      const c = cadeau.getBoundingClientRect();
      if (!vue && o.top < innerHeight - o.height * 0.2 && o.bottom > o.height * 0.2) {
        vue = true;
        suivre("offre");
      }
      // Compté à part : le haut de l'offre peut être vu sans que le prix le soit.
      if (achat.top >= 0 && achat.top < innerHeight - 60) suivre("prix");
      setBarre(achat.bottom < 0 && c.top > innerHeight - c.height * 0.2);
    };
    mesurer();
    addEventListener("scroll", mesurer, { passive: true });
    addEventListener("resize", mesurer);
    return () => {
      removeEventListener("scroll", mesurer);
      removeEventListener("resize", mesurer);
    };
  }, []);
  return (
    <div className="resultat">
      <h2 className="centre">{avecPrenom(profil.prenom, "voici ton mois de l'amour")}</h2>
      <CarteMois p={profil} mois={moisAmour} moisDe={ENVIES.amour.moisDe} />
      <p className="petit centre">Fais une capture de ta carte, c'est cadeau.</p>
      {lectureMoisCle(profil.dateNaissance, "amour", amour ? etat.situation : undefined, etat.approche).map((t) => <p key={t} className="lecture">{t}</p>)}
      <p className="lecture"><strong className="accent-or">{profil.signe.nom} en amour.</strong> {FACON_D_AIMER[profil.signe.nom]}</p>
      {!amour && (
        <p className="encadre">Et ton {moisDe}, c'est <strong>{cle}</strong>.</p>
      )}

      <div id="commande" className="offre">
        <h3>{avecPrenom(profil.prenom, `un jour ressort dans ton ${moisDe}`)}</h3>
        <ul className="dates-cachees">
          {datesCles(profil.dateNaissance, envie).map((d) => (
            <li key={d.date} className={d.raison === "cle" ? "cle" : undefined}>
              {/* Son anniversaire, la personne le connaît : le cacher ferait passer les autres jours pour un faux secret. */}
              <span>{d.raison === "anniversaire" ? d.date : <><span aria-hidden>??</span> {MOIS_LONGS[d.mois - 1]}</>}</span>
              <small>{d.raison === "cle" ? <><Cadenas /> ton {moisDe}</> : d.raison === "anniversaire" ? "ton anniversaire" : "un mois fort"}</small>
            </li>
          ))}
        </ul>
        <p>Tes 5 dates clés sont calculées. Ton rapport te donne les jours cachés, pourquoi chacun compte et quoi en faire.</p>
        {erreur && (
          <p className="erreur">{erreur === "date" ? "La date de naissance n'est pas valide." : "La case n'est pas cochée."}</p>
        )}
        {annule && <p className="petit">Paiement annulé. Tout est resté là, tu peux reprendre quand tu veux.</p>}
        <form id="achat" className="commande" action="/api/checkout" method="post"
          onInvalidCapture={() => {
            // Le navigateur bloque l'envoi : sans ça, l'essai ne se verrait ni à l'écran (navigateur de TikTok) ni dans le suivi.
            suivre("incomplet");
            setManque(etat.prenom.trim() ? "Coche la case pour continuer." : "Écris ton prénom pour continuer.");
          }}
          onChange={() => setManque("")}
          onSubmit={() => { setEnvoi(true); suivre("paiement"); }}>
          {profil.prenom && <input type="hidden" name="prenom" value={profil.prenom} />}
          <input type="hidden" name="date_naissance" value={profil.dateNaissance} />
          <input type="hidden" name="envie" value={etat.envie ?? ""} />
          <input type="hidden" name="situation" value={etat.situation ?? ""} />
          <input type="hidden" name="attente" value={etat.attente ?? ""} />
          <input type="hidden" name="approche" value={etat.approche ?? ""} />
          <input type="hidden" name="visiteur" value={visiteur} />
          <input type="hidden" name="relance" value={relance} />
          {/* L'email se donne chez Stripe, qui le remplit souvent tout seul. S'il a servi pour l'aperçu, on le transmet. */}
          <input type="hidden" name="email" value={email} />
          {commande ? (
            <>
              {!profil.prenom && <ChampPrenom prenom={etat.prenom} setPrenom={setPrenom} name="prenom" />}
              <label className="case">
                <input type="checkbox" name="accord" required />
                <span>
                  J'accepte les <Link href="/cgv">CGV</Link> et je veux recevoir mon rapport tout de suite, ce qui met fin à mon droit de rétractation.
                </span>
              </label>
              {manque && <p className="erreur" role="alert">{manque}</p>}
              <button className="bouton bouton-large" type="submit" disabled={envoi} onClick={() => setManque("")}>
                {envoi ? "Ouverture du paiement…" : `Payer ${prixInsecable}`}
              </button>
            </>
          ) : (
            <button className="bouton bouton-large" type="button" onClick={ouvrirCommande}>Découvrir mes dates · {prixInsecable}</button>
          )}
          <p className="petit centre confiance"><Cadenas /> Une seule fois, sans abonnement. Paiement sécurisé par Stripe.</p>
          <p className="petit centre">Prêt en 2 minutes, à l'écran, par email et en PDF. Pas reçu&nbsp;? On le renvoie ou on te rembourse.</p>
        </form>
        <p className="etiquette">Dans le rapport de Léa (exemple)</p>
        <blockquote className="extrait-date">«&nbsp;{EXTRAIT_DATE[envie === "argent" ? "argent" : "amour"]}&nbsp;»</blockquote>
        <p className="etiquette">Aussi dans ton rapport</p>
        <ul className="inclus">
          {promesses(envie, etat.situation, cle, etat.attente).filter((t) => !t.startsWith("Le jour à retenir")).map((t) => <li key={t}>{t}</li>)}
        </ul>
      </div>

      <PagesRapport envie={envie} />

      <div className="section">
        <h2>2027 est ton <span className="nowrap">année {profil.anneePersonnelle}.</span></h2>
        <p>{SENS_ANNEE[profil.anneePersonnelle]}</p>
      </div>

      <div className="section">
        <h3>Ton énergie en 2027</h3>
        <Courbe energies={energies} cle={rangCle} />
        <p className="petit" style={{ marginTop: 10 }}>
          Tes mois forts : <strong className="accent">{listeFr(meilleursMois(energies))}</strong>. Plus calmes : {listeFr(calmes)}.
          {!meilleursMois(energies).includes(cle) && <> Le losange montre {cle}, ton {moisDe} : l'énergie dit ton rythme, pas l'importance du mois.</>}
        </p>
        <p>L'année s'ouvre en janvier sur ton mois «&nbsp;{mois[0].theme}&nbsp;». <Cadenas /> Tes 12 mois en détail sont dans ton rapport.</p>
      </div>

      <Cadeau profil={profil} etat={etat} setPrenom={setPrenom} visiteur={visiteur} email={email} setEmail={setEmail} relance={relance} setRelance={setRelance} />

      {barre && (
        <div className="barre-achat">
          <button className="bouton bouton-large" onClick={() => { ouvrirCommande(); document.getElementById("commande")?.scrollIntoView({ behavior: "smooth", block: "start" }); }}>
            Découvrir mes dates · {prixInsecable}
          </button>
        </div>
      )}
    </div>
  );
}

// Pour qui a passé la question du prénom : le rapport et l'email en ont besoin.
function ChampPrenom({ prenom, setPrenom, name }: { prenom: string; setPrenom: (s: string) => void; name?: string }) {
  return (
    <input type="text" name={name} required pattern=".*\S.*" maxLength={40} autoComplete="given-name" placeholder="Ton prénom" aria-label="Ton prénom"
      value={prenom} onChange={(e) => setPrenom(e.target.value)} />
  );
}

// Trois vraies pages du rapport d'exemple (Léa), pour montrer ce qu'on achète.
function PagesRapport({ envie }: { envie: Envie }) {
  const c = exemple.contenu;
  const k = c.moisCle;
  const argent = envie === "argent";
  return (
    <div className="section">
      <h3>À quoi ressemble ton rapport</h3>
      <p className="petit">De vraies pages, tirées du rapport de Léa (exemple). Le tien est écrit pour toi.</p>
      <div className="pages-rapport">
        <div className="page-rapport">
          <div className="page-tete">Ton {k.nom} · {k.mois}</div>
          <h4>{k.titre}</h4>
          <p>{k.pendant}</p>
        </div>
        <div className="page-rapport">
          <div className="page-tete">{argent ? "Argent et travail" : "Amour"}</div>
          <p>{(argent ? c.argent : c.amour).split(/\n\s*\n/)[0]}</p>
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
function Cadeau({ profil, etat, setPrenom, visiteur, email, setEmail, relance, setRelance }: {
  profil: Profil; etat: Etat; setPrenom: (s: string) => void; visiteur: string; email: string; setEmail: (s: string) => void;
  relance: string; setRelance: (s: string) => void;
}) {
  const [statut, setStatut] = useState<"" | "envoi" | "ok" | "erreur">("");
  async function envoyer(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setStatut("envoi");
    try {
      const r = await fetch("/api/cadeau", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, prenom: etat.prenom, date: profil.dateNaissance, envie: etat.envie ?? "", situation: etat.situation ?? "", attente: etat.attente ?? "", approche: etat.approche ?? "", visiteur, relance, accord: true }),
      });
      const rep = await r.json().catch(() => null);
      if (rep?.relance) {
        setRelance(rep.relance);
        try { localStorage.setItem(CLE_RELANCE, rep.relance); } catch {}
      }
      setStatut(r.ok ? "ok" : "erreur");
    } catch {
      setStatut("erreur");
    }
  }
  if (statut === "ok") {
    return (
      <div id="cadeau" className="cadeau centre">
        <p className="etiquette">C'est envoyé</p>
        <p>Ton aperçu 2027 arrive dans ta boîte mail. Pense à regarder dans les promotions ou les spams.</p>
      </div>
    );
  }
  return (
    <form id="cadeau" className="cadeau commande" onSubmit={envoyer}>
      <p className="etiquette centre">Pas maintenant&nbsp;?</p>
      <h3 className="centre">Garde ton {ENVIES[etat.envie ?? "amour"].moisDe} par email, c'est offert</h3>
      <p className="petit centre">Ton mois et sa lecture, ton chiffre de l'année et tes mois forts.</p>
      {!profil.prenom && <ChampPrenom prenom={etat.prenom} setPrenom={setPrenom} />}
      <input type="email" required autoComplete="email" inputMode="email" placeholder="toi@exemple.fr" aria-label="Ton email"
        value={email} onChange={(e) => setEmail(e.target.value)} />
      {statut === "erreur" && <p className="erreur">L'envoi n'a pas marché. Vérifie ton email et réessaie.</p>}
      <button className="bouton bouton-large bouton-second" type="submit" disabled={statut === "envoi"}>
        {statut === "envoi" ? "Envoi…" : "Recevoir mon aperçu gratuit"}
      </button>
      <p className="petit centre">En t'inscrivant, tu acceptes de recevoir quelques emails de Ton année 2027. Tu te désinscris en un appui, quand tu veux.</p>
    </form>
  );
}
