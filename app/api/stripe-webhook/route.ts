import { NextResponse, after } from "next/server";
import { stripe } from "@/lib/clients";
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
    const sessionId = event.data.object.id;
    // On répond tout de suite à Stripe, la génération continue en arrière-plan.
    after(() => assurerRapport(sessionId));
  }
  return NextResponse.json({ ok: true });
}
