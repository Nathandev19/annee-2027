import Link from "next/link";
import exemple from "@/content/exemple.json";
import VueRapport from "../VueRapport";

export const metadata = { title: "Exemple : l'année 2027 de Léa, Poissons" };

export default function Exemple() {
  return (
    <main className="page">
      <div className="marque pas-imprimer">
        <Link href="/"><strong>Ton année 2027</strong></Link>
        <span>Exemple : Léa, personnage fictif</span>
      </div>
      <VueRapport prenom={exemple.prenom} dateNaissance={exemple.dateNaissance} contenu={exemple.contenu} />
      <p className="centre pas-imprimer" style={{ marginTop: 30 }}>
        <Link href="/" className="bouton">Calculer mon année 2027</Link>
      </p>
    </main>
  );
}
