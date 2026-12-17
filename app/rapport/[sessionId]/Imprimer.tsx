"use client";
export default function Imprimer() {
  return (
    <p className="centre pas-imprimer">
      <button className="bouton" onClick={() => window.print()}>Enregistrer en PDF</button>
    </p>
  );
}
