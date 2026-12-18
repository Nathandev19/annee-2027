import { NextResponse } from "next/server";
import { lireCommande } from "@/lib/commande";

export const dynamic = "force-dynamic";

// Lecture seule, appelée toutes les 2 secondes par la page d'attente.
export async function GET(_req: Request, { params }: { params: Promise<{ sessionId: string }> }) {
  const { sessionId } = await params;
  if (!sessionId.startsWith("cs_")) return NextResponse.json({ statut: "invalide" }, { status: 400 });
  const etat = await lireCommande(sessionId);
  if (etat.statut === "en_cours") return NextResponse.json(etat);
  return NextResponse.json({ statut: etat.statut });
}
