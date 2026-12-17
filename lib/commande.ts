import { db, stripe, resend, EXPEDITEUR } from "./clients";
import { ENVIES, Envie, profilDepuis, SITUATIONS, Situation } from "./astro";
import { genererRapport, Rapport } from "./report";
import { SITE_URL } from "./config";

export type Etat =
  | { statut: "non_paye" }
  | { statut: "en_cours" }
  | { statut: "erreur" }
  | { statut: "pret"; prenom: string; dateNaissance: string; contenu: Rapport };

// Lit l'état d'une commande sans rien déclencher.
export async function lireCommande(sessionId: string): Promise<Etat> {
  const { data } = await db().from("rapports").select("*").eq("session_id", sessionId).maybeSingle();
  if (data?.statut === "pret") {
    return { statut: "pret", prenom: data.prenom, dateNaissance: data.date_naissance, contenu: data.contenu };
  }
  if (data?.statut === "en_cours") return { statut: "en_cours" };
  if (data?.statut === "erreur") return { statut: "erreur" };
  return { statut: "non_paye" };
}

// Idempotent : appelé par le webhook Stripe ET par la page du rapport.
// Un seul appel génère réellement grâce à la clé primaire session_id.
export async function assurerRapport(sessionId: string): Promise<Etat> {
  const session = await stripe().checkout.sessions.retrieve(sessionId);
  if (session.payment_status !== "paid") return { statut: "non_paye" };

  const prenom = session.metadata?.prenom ?? "";
  const dateNaissance = session.metadata?.date_naissance ?? "";
  const email = session.customer_details?.email ?? session.customer_email ?? "";
  const envie = session.metadata?.envie as Envie | undefined;
  const situation = session.metadata?.situation as Situation | undefined;
  const contexte = {
    envie: envie && Object.hasOwn(ENVIES, envie) ? envie : undefined,
    situation: situation && Object.hasOwn(SITUATIONS, situation) ? situation : undefined,
  };

  const base = db();
  const { error: conflit } = await base.from("rapports").insert({
    session_id: sessionId,
    email,
    prenom,
    date_naissance: dateNaissance,
  });

  if (conflit) {
    // Une ligne existe déjà : soit prête, soit en cours, soit en erreur (on retente alors).
    const etat = await lireCommande(sessionId);
    if (etat.statut !== "erreur") return etat;
    const { data: reprise } = await base
      .from("rapports")
      .update({ statut: "en_cours", erreur: null, maj_le: new Date().toISOString() })
      .eq("session_id", sessionId)
      .eq("statut", "erreur")
      .select();
    if (!reprise?.length) return lireCommande(sessionId);
  }

  try {
    const contenu = await genererRapport(profilDepuis(prenom, dateNaissance), contexte);
    await base
      .from("rapports")
      .update({ statut: "pret", contenu, maj_le: new Date().toISOString() })
      .eq("session_id", sessionId);
    await envoyerEmail(sessionId, email, prenom);
    return { statut: "pret", prenom, dateNaissance, contenu };
  } catch (e) {
    console.error("Échec génération", sessionId, e);
    await base
      .from("rapports")
      .update({ statut: "erreur", erreur: String(e), maj_le: new Date().toISOString() })
      .eq("session_id", sessionId);
    return { statut: "erreur" };
  }
}

async function envoyerEmail(sessionId: string, email: string, prenom: string) {
  if (!email) return;
  const lien = `${SITE_URL}/rapport/${sessionId}`;
  try {
    await resend().emails.send({
      from: EXPEDITEUR(),
      to: email,
      subject: `${prenom}, ton année 2027 est prête`,
      html: `<div style="font-family:Georgia,serif;max-width:520px;margin:auto;padding:24px;color:#141414">
        <h1 style="font-weight:normal">${escapeHtml(prenom)}, ton année 2027 est prête.</h1>
        <p>Ton rapport complet t'attend ici :</p>
        <p><a href="${lien}" style="display:inline-block;background:#141414;color:#ffffff;padding:14px 22px;border-radius:2px;text-decoration:none">Lire mon année 2027</a></p>
        <p style="color:#666;font-size:13px">Garde cet email : ce lien est personnel et reste valable. Tu peux aussi enregistrer ton rapport en PDF depuis la page.</p>
      </div>`,
    });
    await db().from("rapports").update({ email_envoye: true }).eq("session_id", sessionId);
  } catch (e) {
    console.error("Échec email", sessionId, e);
  }
}

function escapeHtml(s: string) {
  return s.replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]!);
}
