import { NextResponse } from "next/server";
import { relever } from "@/lib/buffer";

export const dynamic = "force-dynamic";
export const maxDuration = 60;

// Appelée chaque matin par Vercel (vercel.json). Sans mot de passe : elle ne renvoie aucun chiffre
// et relever() refuse de repartir avant 3 heures.
export async function GET() {
  await relever();
  return NextResponse.json({ ok: true });
}
