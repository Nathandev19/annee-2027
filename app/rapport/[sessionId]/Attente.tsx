"use client";
import { useEffect, useState } from "react";
import { profilDepuis } from "@/lib/astro";
import { CarteAnnee } from "../../Composants";

const ETAPES = [
  "Lecture de ton signe et de ta planète",
  "Rédaction de tes mois, de janvier à juin",
  "Rédaction de tes mois, de juillet à décembre",
  "Amour, argent et travail, énergie",
  "Tes dates clés et ta lettre de fin",
];

type Etat = { statut: string; prenom?: string; dateNaissance?: string; avancement?: number };

export default function Attente({ sessionId, prenom, dateNaissance }: { sessionId: string; prenom?: string; dateNaissance?: string }) {
  const [etat, setEtat] = useState<Etat>({ statut: "en_cours", prenom, dateNaissance, avancement: 0 });
  const [debut] = useState(() => Date.now());
  const [maintenant, setMaintenant] = useState(() => Date.now());

  useEffect(() => {
    let fini = false;
    // Lance la génération si le webhook Stripe ne l'a pas déjà fait (sans bloquer l'affichage).
    let essais = 0;
    const lancer = () =>
      fetch("/api/generate", { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({ sessionId }) })
        .then((r) => r.json())
        .then((r) => {
          if (!fini && r.statut === "non_paye" && essais++ < 5) setTimeout(lancer, 3000);
        })
        .catch(() => {});
    lancer();
    const suivre = setInterval(async () => {
      const r: Etat = await fetch(`/api/etat/${sessionId}`, { cache: "no-store" }).then((x) => x.json()).catch(() => null);
      if (!r || fini) return;
      if (r.statut === "pret") {
        fini = true;
        window.location.reload();
        return;
      }
      setEtat((e) => ({ ...e, ...r, prenom: r.prenom ?? e.prenom, dateNaissance: r.dateNaissance ?? e.dateNaissance }));
    }, 2000);
    const horloge = setInterval(() => setMaintenant(Date.now()), 250);
    return () => { fini = true; clearInterval(suivre); clearInterval(horloge); };
  }, [sessionId]);

  if (etat.statut === "non_paye" && maintenant - debut > 20000)
    return <p className="centre">Nous ne trouvons pas de paiement pour cette commande. Si tu as été débité·e, écris-nous : on règle ça vite.</p>;
  if (etat.statut === "erreur")
    return <p className="centre">Un souci est survenu pendant l'écriture de ton rapport. Recharge la page dans une minute : on le relance automatiquement. Il te sera aussi envoyé par email.</p>;

  // Barre honnête : elle suit les parties réellement terminées (sur 4), et avance doucement entre deux.
  const faites = etat.avancement ?? 0;
  const secondes = (maintenant - debut) / 1000;
  const doux = 1 - Math.exp(-secondes / 14);
  const pct = Math.min(96, Math.max(8 + faites * 22, 8 + doux * 80));
  const etape = Math.min(ETAPES.length - 1, Math.floor((pct / 100) * ETAPES.length));
  const profil = etat.prenom && etat.dateNaissance ? profilDepuis(etat.prenom, etat.dateNaissance) : null;

  return (
    <div className="centre attente">
      <p className="petit">Paiement reçu, merci{etat.prenom ? ` ${etat.prenom}` : ""}.</p>
      <h1>Ton rapport s'écrit</h1>
      {profil && <CarteAnnee p={profil} />}
      <div className="progression" aria-hidden><div style={{ width: `${pct}%` }} /></div>
      <ul className="calcul">
        {ETAPES.map((t, i) => (
          <li key={t} className={i < etape ? "fait" : i === etape ? "encours" : ""}>{t}</li>
        ))}
      </ul>
      <p className="petit">Environ 30 secondes. Tu le reçois aussi par email, en PDF.</p>
    </div>
  );
}
