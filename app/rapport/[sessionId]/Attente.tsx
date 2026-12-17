"use client";
import { useEffect, useState } from "react";
import { Roue } from "../../Composants";

const PHRASES = [
  "Calcul de ton année personnelle…",
  "Lecture de ton signe et de ta planète…",
  "Rédaction de tes 12 mois…",
  "Choix de tes dates clés…",
  "Mise en page de ton rapport…",
];

export default function Attente({ sessionId }: { sessionId: string }) {
  const [i, setI] = useState(0);
  const [statut, setStatut] = useState<string>("en_cours");

  useEffect(() => {
    const t = setInterval(() => setI((x) => (x + 1) % PHRASES.length), 4000);
    let annule = false;
    async function lancer(essai: number) {
      const r = await fetch("/api/generate", {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({ sessionId }),
      }).then((x) => x.json()).catch(() => ({ statut: "en_cours" }));
      if (annule) return;
      if (r.statut === "pret") return window.location.reload();
      if (r.statut === "non_paye" && essai < 5) return setTimeout(() => lancer(essai + 1), 3000);
      if (r.statut === "en_cours") return setTimeout(() => lancer(essai), 8000);
      setStatut(r.statut);
    }
    lancer(0);
    return () => { annule = true; clearInterval(t); };
  }, [sessionId]);

  if (statut === "non_paye")
    return <p className="centre">Nous ne trouvons pas de paiement pour cette commande. Si tu as été débité·e, réponds à l'email de confirmation Stripe.</p>;
  if (statut === "erreur")
    return <p className="centre">Un souci est survenu pendant l'écriture de ton rapport. Recharge la page dans une minute : on le relance automatiquement. Il te sera aussi envoyé par email.</p>;
  return (
    <div className="centre" style={{ paddingTop: 40 }}>
      <div className="attente-roue"><Roue petite /></div>
      <h1>Ton rapport est en cours de rédaction</h1>
      <p className="petit">{PHRASES[i]}</p>
      <p className="petit">Cela prend environ une minute. Tu recevras aussi le lien par email.</p>
    </div>
  );
}
