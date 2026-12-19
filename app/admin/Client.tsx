"use client";
import { useRouter } from "next/navigation";
import { useEffect, useState, useTransition } from "react";
import { exclure } from "@/lib/suivi-client";

// Ouvrir /admin exclut ce navigateur du suivi, pour ne pas fausser les chiffres.
export function Exclure() {
  useEffect(() => exclure(), []);
  return null;
}

// Changement de période sans rechargement : l'ancien contenu reste affiché, estompé, le temps du calcul.
export function Contenu({ periodes, actuelle, children }: { periodes: [string, string][]; actuelle: string; children: React.ReactNode }) {
  const router = useRouter();
  const [enCours, demarrer] = useTransition();
  const [choisie, setChoisie] = useState(actuelle);
  useEffect(() => setChoisie(actuelle), [actuelle]);
  return (
    <>
      <nav className="periodes">
        {periodes.map(([k, label]) => (
          <button
            key={k}
            className={k === choisie ? "actif" : ""}
            onMouseEnter={() => router.prefetch(`/admin?p=${k}`)}
            onClick={() => { setChoisie(k); demarrer(() => router.replace(`/admin?p=${k}`, { scroll: false })); }}
          >
            {label}
          </button>
        ))}
      </nav>
      <div className={`contenu${enCours ? " charge" : ""}`}>{children}</div>
    </>
  );
}
