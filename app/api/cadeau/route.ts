import { NextResponse } from "next/server";
import { db, resend, EXPEDITEUR } from "@/lib/clients";
import { APPROCHES, Approche, ATTENTES, Attente, ENVIES, Envie, moisCle, moisDe2027, profilDepuis, SENS_ANNEE, SITUATIONS, Situation } from "@/lib/astro";
import { PRIX_AFFICHE, SITE_URL } from "@/lib/config";
import { lectureMoisCle, promesses } from "@/lib/lectures";
import { ancreOffre, RELANCE_OK } from "@/lib/lien-offre";

// Cadeau gratuit : le mois clé par email, l'adresse gardée dans les contacts Resend, et une seule relance deux jours après.
const MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"];
const DELAI_RELANCE = 48 * 3600 * 1000;
const EMAIL_OK = /^[^\s@<>"']+@[^\s@<>"']+\.[a-z]{2,}$/i;
const liste = (x: string[]) => (x.length <= 1 ? x.join("") : `${x.slice(0, -1).join(", ")} et ${x[x.length - 1]}`);
const esc = (s: string) => s.replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]!);
const majuscule = (s: string) => s[0].toUpperCase() + s.slice(1);

const gabarit = (corps: string, desinscription: string | null) => `<div style="font-family:Georgia,serif;max-width:520px;margin:auto;padding:24px;color:#141414;line-height:1.55">
        ${corps}
        <p style="color:#888;font-size:12px;margin-top:28px">Tu reçois cet email parce que tu as demandé ton aperçu sur ton2027.app. Pour ne plus rien recevoir, ${desinscription ? `<a href="${desinscription}" style="color:#888">désinscris-toi ici</a> ou ` : ""}réponds simplement « stop ». Contenu de divertissement fondé sur l'astrologie et la numérologie.</p>
      </div>`;
const bouton = (lien: string, texte: string) => `<p><a href="${lien}" style="display:inline-block;background:#141414;color:#ffffff;padding:14px 22px;border-radius:2px;text-decoration:none">${texte}</a></p>`;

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
  const envieBrute = String(b.envie ?? "");
  const situationBrute = String(b.situation ?? "");
  const envie: Envie = Object.hasOwn(ENVIES, envieBrute) ? (envieBrute as Envie) : "amour";
  const situation = Object.hasOwn(SITUATIONS, situationBrute) ? (situationBrute as Situation) : undefined;
  const attenteBrute = String(b.attente ?? "");
  const approcheBrute = String(b.approche ?? "");
  const attente = Object.hasOwn(ATTENTES, attenteBrute) ? (attenteBrute as Attente) : undefined;
  const approche = Object.hasOwn(APPROCHES, approcheBrute) ? (approcheBrute as Approche) : undefined;
  const ancienne = String(b.relance ?? "");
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
  const cle = moisCle(p.dateNaissance, envie);
  const { moisDe } = ENVIES[envie];
  const lecture = lectureMoisCle(p.dateNaissance, envie, situation, approche);
  // Le lien rouvre l'offre avec les réponses déjà données, sans refaire le quiz.
  const lien = (campagne: string, relance?: string) =>
    `${SITE_URL}/?utm_source=email&utm_medium=email&utm_campaign=${campagne}${ancreOffre({ prenom, date, envie, situation, attente, approche, relance })}`;
  const envoi = resend();

  // Contact d'abord. Une clé Resend limitée à l'envoi ne saurait ni annuler la relance ni désinscrire : dans ce cas, pas de relance.
  let contact: string | undefined;
  try {
    const { data, error } = await envoi.contacts.create({ email, firstName: prenom, unsubscribed: false });
    contact = data?.id;
    if (error && /already exists/i.test(error.message)) contact = (await envoi.contacts.get({ email })).data?.id;
    else if (error) console.error("Cadeau : contact", error.message);
  } catch (e) {
    console.error("Cadeau : contact", e);
  }

  const desinscription = (suite = "") => (contact ? `${SITE_URL}/desinscription?c=${contact}${suite}` : null);

  // La relance est programmée avant le cadeau : l'email du cadeau contient de quoi l'annuler.
  let relance: string | undefined;
  if (contact) {
    try {
      if (RELANCE_OK.test(ancienne)) await envoi.emails.cancel(ancienne); // une seule relance, même si l'aperçu est redemandé
      const { data, error } = await envoi.emails.send({
        from: EXPEDITEUR(),
        to: email,
        subject: `${prenom}, que faire en ${cle} ?`,
        scheduledAt: new Date(Date.now() + DELAI_RELANCE).toISOString(),
        html: gabarit(`<h1 style="font-weight:normal;margin:0 0 12px">${esc(prenom)}, ton ${moisDe} est ${esc(cle)}.</h1>
        <p>${esc(lecture[0])}</p>
        <p>Dans ton rapport, tu trouves :</p>
        <ul style="padding-left:18px">${promesses(envie, situation, cle, attente).map((x) => `<li style="margin-bottom:6px">${esc(x)}</li>`).join("")}</ul>
        <p>Il est écrit pour ta date de naissance et tes réponses. ${PRIX_AFFICHE}, une seule fois, sans abonnement.</p>
        ${bouton(lien("relance"), "Voir mon rapport")}
        <p>C'est le seul rappel, on ne t'écrira pas tous les jours.</p>`, desinscription()),
      });
      if (error) console.error("Cadeau : relance", error.message);
      relance = data?.id;
    } catch (e) {
      console.error("Cadeau : relance", e);
    }
  }

  try {
    const { error } = await envoi.emails.send({
      from: EXPEDITEUR(),
      to: email,
      subject: `${prenom}, ton ${moisDe} en 2027`,
      html: gabarit(`<p style="color:#8a7340;letter-spacing:.08em;font-size:12px;text-transform:uppercase">Ton ${moisDe} · offert</p>
        <h1 style="font-weight:normal;margin:0 0 12px">${esc(prenom)}, c'est <strong>${esc(cle)}</strong>.</h1>
        ${lecture.map((x) => `<p>${esc(x)}</p>`).join("")}
        <table style="width:100%;border-collapse:collapse;margin:18px 0;font-size:15px">
          ${[
            ...(envie === "amour" ? [] : [["Ton mois de l'amour", moisCle(p.dateNaissance, "amour")]]),
            ["Ton signe", p.signe.nom],
            ["Ton année 2027", `${p.anneePersonnelle} · ${SENS_ANNEE[p.anneePersonnelle].split(" : ")[0]}`],
            ["Tes mois forts", majuscule(liste(forts))],
          ].map(([a, v]) => `<tr><td style="padding:8px 0;border-top:1px solid #ddd;color:#666">${esc(a)}</td><td style="padding:8px 0;border-top:1px solid #ddd">${esc(v)}</td></tr>`).join("")}
        </table>
        <p>Quoi faire en ${esc(cle)}, quoi préparer d'ici là, tes 12 mois et tes 5 dates clés sont dans ton rapport complet (${PRIX_AFFICHE}, une seule fois).</p>
        ${bouton(lien("cadeau", relance), `Que faire en ${esc(cle)} ?`)}`, desinscription(relance ? `&r=${relance}` : "")),
    });
    if (error) throw new Error(error.message);
  } catch (e) {
    console.error("Cadeau : échec email", e);
    if (relance) await envoi.emails.cancel(relance).catch(() => {});
    return NextResponse.json({ ok: false, erreur: "envoi" }, { status: 502 });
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
  return NextResponse.json({ ok: true, relance });
}
