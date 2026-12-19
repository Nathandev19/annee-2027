import { NextResponse } from "next/server";
import { db, resend, EXPEDITEUR } from "@/lib/clients";
import { ENVIES, Envie, moisCle, moisDe2027, profilDepuis, SENS_ANNEE } from "@/lib/astro";
import { PRIX_AFFICHE, SITE_URL } from "@/lib/config";

// Cadeau gratuit : l'aperçu 2027 par email, et l'adresse gardée dans les contacts Resend pour les relances.
const MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"];
const EMAIL_OK = /^[^\s@<>"']+@[^\s@<>"']+\.[a-z]{2,}$/i;
const liste = (x: string[]) => (x.length <= 1 ? x.join("") : `${x.slice(0, -1).join(", ")} et ${x[x.length - 1]}`);
const esc = (s: string) => s.replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]!);

export async function POST(req: Request) {
  let b: Record<string, unknown>;
  try {
    b = await req.json();
  } catch {
    return NextResponse.json({ ok: false }, { status: 400 });
  }
  const email = String(b.email ?? "").trim().toLowerCase().slice(0, 120);
  const prenom = String(b.prenom ?? "").trim().slice(0, 40);
  const date = String(b.date ?? "");
  const envie = String(b.envie ?? "") as Envie;
  const visiteur = String(b.visiteur ?? "").slice(0, 64);
  if (!EMAIL_OK.test(email) || !prenom || b.accord !== true) return NextResponse.json({ ok: false, erreur: "email" }, { status: 400 });
  let p;
  try {
    p = profilDepuis(prenom, date);
  } catch {
    return NextResponse.json({ ok: false, erreur: "date" }, { status: 400 });
  }

  const mois = moisDe2027(p.dateNaissance);
  const max = Math.max(...mois.map((m) => m.energie));
  const forts = mois.flatMap((m, i) => (m.energie === max ? [MOIS[i]] : []));
  const cle = Object.hasOwn(ENVIES, envie) ? moisCle(p.dateNaissance, envie) : null;
  const lien = `${SITE_URL}/?signe=${encodeURIComponent(p.signe.nom)}&utm_source=email&utm_medium=email&utm_campaign=cadeau`;

  try {
    const { error } = await resend().emails.send({
      from: EXPEDITEUR(),
      to: email,
      subject: `${prenom}, ta carte 2027 : année ${p.anneePersonnelle}`,
      html: `<div style="font-family:Georgia,serif;max-width:520px;margin:auto;padding:24px;color:#141414;line-height:1.55">
        <p style="color:#8a7340;letter-spacing:.08em;font-size:12px;text-transform:uppercase">Ton aperçu 2027 · offert</p>
        <h1 style="font-weight:normal;margin:0 0 12px">${esc(prenom)}, 2027 est ton année ${p.anneePersonnelle}.</h1>
        <p>${esc(SENS_ANNEE[p.anneePersonnelle] ?? "")}</p>
        <table style="width:100%;border-collapse:collapse;margin:18px 0;font-size:15px">
          <tr><td style="padding:8px 0;border-top:1px solid #ddd;color:#666">Ton signe</td><td style="padding:8px 0;border-top:1px solid #ddd">${esc(p.signe.nom)}</td></tr>
          <tr><td style="padding:8px 0;border-top:1px solid #ddd;color:#666">Chemin de vie</td><td style="padding:8px 0;border-top:1px solid #ddd">${p.cheminDeVie}</td></tr>
          <tr><td style="padding:8px 0;border-top:1px solid #ddd;color:#666">Tes mois forts</td><td style="padding:8px 0;border-top:1px solid #ddd">${esc(liste(forts))}</td></tr>
          ${cle ? `<tr><td style="padding:8px 0;border-top:1px solid #ddd;color:#666">Ton mois clé pour ${esc(ENVIES[envie].mots)}</td><td style="padding:8px 0;border-top:1px solid #ddd"><strong>${esc(cle)}</strong></td></tr>` : ""}
        </table>
        <p>Ce que tu dois faire ${cle ? `en ${esc(cle)}` : "chaque mois"}, tes 12 mois en détail, l'amour, l'argent et tes 5 dates clés sont dans ton rapport complet (${PRIX_AFFICHE}, une seule fois).</p>
        <p><a href="${lien}" style="display:inline-block;background:#141414;color:#ffffff;padding:14px 22px;border-radius:2px;text-decoration:none">Voir mon année complète</a></p>
        <p style="color:#888;font-size:12px;margin-top:28px">Tu reçois cet email parce que tu as demandé ton aperçu sur ton2027.app. Pour ne plus rien recevoir, réponds simplement « stop ». Contenu de divertissement fondé sur l'astrologie et la numérologie.</p>
      </div>`,
    });
    if (error) throw new Error(error.message);
  } catch (e) {
    console.error("Cadeau : échec email", e);
    return NextResponse.json({ ok: false, erreur: "envoi" }, { status: 502 });
  }

  // Contact pour les relances (Resend > Contacts). Un échec ici ne bloque pas le cadeau.
  try {
    const { error } = await resend().contacts.create({ email, firstName: prenom, unsubscribed: false });
    if (error && !/already exists/i.test(error.message)) console.error("Cadeau : contact", error.message);
  } catch (e) {
    console.error("Cadeau : contact", e);
  }

  // Compté dans /admin (« Emails récupérés »), avec les mêmes filtres que le suivi.
  const h = req.headers;
  const compte =
    visiteur && visiteur !== "exclu" &&
    (!process.env.VERCEL_ENV || process.env.VERCEL_ENV === "production") &&
    !(h.get("cookie") ?? "").includes("annee2027-exclu=1") &&
    /^https:\/\/(www\.)?ton2027\.app(\/|$)/.test(h.get("origin") ?? h.get("referer") ?? "");
  if (compte) {
    const { error } = await db().from("evenements").insert({ visiteur, etape: "cadeau" });
    if (error) console.error("Cadeau : suivi", error.message);
  }
  return NextResponse.json({ ok: true });
}
