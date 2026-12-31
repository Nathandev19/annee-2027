import { NextResponse } from "next/server";
import { stripe } from "@/lib/clients";
import { APPROCHES, ATTENTES, ENVIES, profilDepuis, SITUATIONS } from "@/lib/astro";
import { RELANCE_OK } from "@/lib/lien-offre";
import { NOM_PRODUIT, PRIX_CENTIMES, SITE_URL } from "@/lib/config";

export async function POST(req: Request) {
  const form = await req.formData();
  const prenom = String(form.get("prenom") ?? "").trim().slice(0, 40);
  const dateNaissance = String(form.get("date_naissance") ?? "");
  const email = String(form.get("email") ?? "").trim();
  const visiteur = String(form.get("visiteur") ?? "").slice(0, 64);
  const relance = String(form.get("relance") ?? "");
  const accord = form.get("accord") === "on";
  const envieBrute = String(form.get("envie") ?? "");
  const situationBrute = String(form.get("situation") ?? "");
  const envie = Object.hasOwn(ENVIES, envieBrute) ? envieBrute : "";
  const situation = Object.hasOwn(SITUATIONS, situationBrute) ? situationBrute : "";
  const attenteBrute = String(form.get("attente") ?? "");
  const approcheBrute = String(form.get("approche") ?? "");
  const attente = Object.hasOwn(ATTENTES, attenteBrute) ? attenteBrute : "";
  const approche = Object.hasOwn(APPROCHES, approcheBrute) ? approcheBrute : "";

  if (!prenom || !accord) {
    return NextResponse.redirect(`${SITE_URL}/?erreur=formulaire`, 303);
  }
  let profil;
  try {
    profil = profilDepuis(prenom, dateNaissance);
  } catch {
    return NextResponse.redirect(`${SITE_URL}/?erreur=date`, 303);
  }

  const session = await stripe().checkout.sessions.create({
    mode: "payment",
    // Sans adresse valide, Stripe la demande sur sa page de paiement.
    customer_email: /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email) ? email : undefined,
    locale: "fr",
    line_items: [
      {
        quantity: 1,
        price_data: {
          currency: "eur",
          unit_amount: PRIX_CENTIMES,
          product_data: {
            name: `${NOM_PRODUIT} : ${prenom}, ${profil.signe.nom}`,
            description: "Rapport personnalisé livré immédiatement en ligne et par email.",
          },
        },
      },
    ],
    // Sur le relevé bancaire : « AIMERA* TON2027 » au lieu de « AIMERA » seul (évite les litiges « je ne reconnais pas ce paiement »).
    payment_intent_data: {
      statement_descriptor_suffix: "TON2027",
      description: `${NOM_PRODUIT} : ${prenom}`,
    },
    metadata: {
      prenom,
      date_naissance: dateNaissance,
      envie,
      situation,
      attente,
      approche,
      visiteur, // relie l'achat au parcours du visiteur (page /admin)
      relance: RELANCE_OK.test(relance) ? relance : "", // email de relance à annuler, voir lib/commande.ts
      // Preuve du consentement à l'exécution immédiate (renonciation au droit de rétractation).
      renonciation_retractation: new Date().toISOString(),
    },
    success_url: `${SITE_URL}/rapport/{CHECKOUT_SESSION_ID}`,
    cancel_url: `${SITE_URL}/?annule=1`,
  });

  return NextResponse.redirect(session.url!, 303);
}
