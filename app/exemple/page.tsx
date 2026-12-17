import Link from "next/link";
import exemple from "@/content/exemple.json";
import VueRapport from "../VueRapport";

export const metadata = { title: "Exemple : l'année 2027 de Léa, Poissons" };

export default function Exemple() {
  return (
    <main className="page">
      <p className="petit centre pas-imprimer">Exemple de rapport pour Léa, une Poissons (personnage fictif) née le 14 mars 2001.</p>
      <VueRapport prenom={exemple.prenom} dateNaissance={exemple.dateNaissance} contenu={exemple.contenu} />
      <p className="centre pas-imprimer">
        <Link href="/#commande" className="bouton">Je veux mon année 2027</Link>
      </p>
    </main>
  );
}
