import { lireCommande } from "@/lib/commande";
import VueRapport from "../../VueRapport";
import Attente from "./Attente";
import Imprimer from "./Imprimer";

export const dynamic = "force-dynamic";
export const metadata = { title: "Ton année 2027", robots: { index: false } };

export default async function PageRapport({ params }: { params: Promise<{ sessionId: string }> }) {
  const { sessionId } = await params;
  const etat = await lireCommande(sessionId);
  return (
    <main className="page">
      {etat.statut === "pret" ? (
        <>
          <VueRapport prenom={etat.prenom} dateNaissance={etat.dateNaissance} contenu={etat.contenu} />
          <Imprimer />
        </>
      ) : (
        <Attente sessionId={sessionId} />
      )}
    </main>
  );
}
