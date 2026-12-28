import { NextResponse } from "next/server";
import { resend } from "@/lib/clients";
import { SITE_URL } from "@/lib/config";
import { RELANCE_OK } from "@/lib/lien-offre";

// c : contact Resend à désinscrire. r : relance encore programmée, à annuler. Aucun email dans l'adresse.
export async function POST(req: Request) {
  const form = await req.formData().catch(() => null);
  const contact = String(form?.get("c") ?? "");
  const relance = String(form?.get("r") ?? "");
  let ok = false;
  if (RELANCE_OK.test(contact)) {
    try {
      const { error } = await resend().contacts.update({ id: contact, unsubscribed: true });
      if (error) console.error("Désinscription : contact", error.message);
      ok = !error;
      if (RELANCE_OK.test(relance)) {
        const { error: refus } = await resend().emails.cancel(relance);
        if (refus) {
          // Refus normal si la relance est déjà partie ou annulée. Si elle est encore prévue, on ne dit pas « c'est fait ».
          const { data } = await resend().emails.get(relance);
          if (!data || data.last_event === "scheduled") ok = false;
        }
      }
    } catch (e) {
      console.error("Désinscription", e);
      ok = false;
    }
  }
  return NextResponse.redirect(`${SITE_URL}/desinscription?${ok ? "fait" : "echec"}=1`, 303);
}
