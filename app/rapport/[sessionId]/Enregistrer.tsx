"use client";
import { useEffect, useRef, useState } from "react";

// Sur iPhone : ouvre la feuille de partage (« Enregistrer dans Fichiers », AirDrop, WhatsApp…).
// Ailleurs : téléchargement direct du fichier PDF.
export default function Enregistrer({ sessionId, nomFichier }: { sessionId: string; nomFichier: string }) {
  const url = `/api/pdf/${sessionId}`;
  const fichier = useRef<File | null>(null);
  const [pret, setPret] = useState(false);

  // Le PDF est préparé dès l'ouverture de la page : au clic, la feuille de partage s'ouvre tout de suite.
  useEffect(() => {
    fetch(url)
      .then((r) => (r.ok ? r.blob() : Promise.reject()))
      .then((b) => {
        fichier.current = new File([b], nomFichier, { type: "application/pdf" });
        setPret(true);
      })
      .catch(() => {});
  }, [url, nomFichier]);

  async function enregistrer() {
    const f = fichier.current;
    if (f && navigator.canShare?.({ files: [f] })) {
      try {
        await navigator.share({ files: [f], title: "Ton année 2027" });
        return;
      } catch (e) {
        if ((e as Error).name === "AbortError") return;
      }
    }
    const a = document.createElement("a");
    a.href = f ? URL.createObjectURL(f) : url;
    a.download = nomFichier;
    document.body.appendChild(a);
    a.click();
    a.remove();
  }

  return (
    <p className="centre">
      <button className="bouton" onClick={enregistrer}>
        {pret ? "Enregistrer mon rapport en PDF" : "Préparation du PDF…"}
      </button>
    </p>
  );
}
