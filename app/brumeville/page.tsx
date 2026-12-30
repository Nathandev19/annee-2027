import Link from "next/link";

// Google exige une page d'accueil publique pour l'outil qui envoie nos vidéos sur YouTube
// (tiktok/youtube/publier.py). Rien ici ne concerne Ton année 2027 : page hors des moteurs de recherche.
export const metadata = { title: { absolute: "Brumeville Publication" }, description: "L'outil interne qui met en ligne les vidéos de la chaîne Brumeville.", robots: { index: false } };

export default function Brumeville() {
  return (
    <main className="page">
      <h1>Brumeville Publication</h1>
      <p>Brumeville Publication est l&apos;outil interne de la chaîne YouTube <a href="https://www.youtube.com/@brumeville.histoires">Brumeville</a>, des histoires courtes en animation.</p>
      <p>Il sert à une seule chose : envoyer nos propres vidéos sur notre propre chaîne, avec leur titre, leur description et leur heure de sortie. Il n&apos;est pas ouvert au public et personne d&apos;autre ne peut y relier son compte.</p>
      <p>Il utilise les services de l&apos;API YouTube.</p>
      <p><Link href="/brumeville/confidentialite">Règles de confidentialité</Link></p>
    </main>
  );
}
