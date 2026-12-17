import { NextResponse } from "next/server";
import { assurerRapport } from "@/lib/commande";

export const maxDuration = 300;

export async function POST(req: Request) {
  const { sessionId } = await req.json();
  if (typeof sessionId !== "string" || !sessionId.startsWith("cs_")) {
    return NextResponse.json({ statut: "invalide" }, { status: 400 });
  }
  const etat = await assurerRapport(sessionId);
  return NextResponse.json({ statut: etat.statut });
}
