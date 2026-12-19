import { NextResponse, after } from "next/server";
import { db, stripe } from "@/lib/clients";
import { assurerRapport } from "@/lib/commande";

export const maxDuration = 300;

export async function POST(req: Request) {
  const signature = req.headers.get("stripe-signature") ?? "";
  const corps = await req.text();
  let event;
  try {
    event = stripe().webhooks.constructEvent(corps, signature, process.env.STRIPE_WEBHOOK_SECRET ?? "");
  } catch {
    return NextResponse.json({ ok: false }, { status: 400 });
  }

  if (event.type === "checkout.session.completed") {
    const session = event.data.object;
    const sessionId = session.id;
    // Suivi du trafic : l'achat, une seule fois par session même si Stripe renvoie l'événement.
    if (session.metadata?.visiteur !== "exclu") await db()
      .from("evenements")
      .upsert(
        { visiteur: session.metadata?.visiteur || `stripe:${sessionId}`, etape: "achat", montant: session.amount_total, commande: sessionId },
        { onConflict: "commande", ignoreDuplicates: true },
      )
      .then(({ error }) => error && console.error("Suivi achat", error.message));
    // On répond tout de suite à Stripe, la génération continue en arrière-plan.
    after(() => assurerRapport(sessionId));
  }
  return NextResponse.json({ ok: true });
}
