import { lireCommande } from "@/lib/commande";
import { nomFichierPdf, pdfRapport } from "@/lib/pdf";

export const maxDuration = 60;

export async function GET(_req: Request, { params }: { params: Promise<{ sessionId: string }> }) {
  const { sessionId } = await params;
  if (!sessionId.startsWith("cs_")) return new Response("Introuvable", { status: 404 });
  const etat = await lireCommande(sessionId);
  if (etat.statut !== "pret") return new Response("Rapport pas encore prêt", { status: 404 });
  const pdf = await pdfRapport(etat.prenom, etat.dateNaissance, etat.contenu);
  return new Response(new Uint8Array(pdf), {
    headers: {
      "content-type": "application/pdf",
      "content-disposition": `attachment; filename="${nomFichierPdf(etat.prenom)}"`,
      "cache-control": "private, max-age=3600",
    },
  });
}
