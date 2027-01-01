import { NextResponse } from "next/server";
import { db } from "@/lib/clients";

const ETAPES = new Set(["accueil", "portrait", "prenom", "prenom_fin", "sans_prenom", "date", "signe", "envie", "coeur", "attente", "approche", "apercu", "offre", "prix", "bouton", "incomplet", "paiement", "annule"]);
const court = (v: unknown, n = 120) => (typeof v === "string" && v ? v.slice(0, n) : null);

export async function POST(req: Request) {
  let b: Record<string, unknown>;
  try {
    b = await req.json();
  } catch {
    return NextResponse.json({ ok: false }, { status: 400 });
  }
  const etape = String(b.etape ?? "");
  const visiteur = court(b.visiteur, 64);
  if (!ETAPES.has(etape) || !visiteur || visiteur === "exclu") return NextResponse.json({ ok: false }, { status: 400 });
  // Seuls les vrais visiteurs du vrai site comptent : pas les prévisualisations, pas l'équipe, pas les robots.
  const h = req.headers;
  if (process.env.VERCEL_ENV && process.env.VERCEL_ENV !== "production") return NextResponse.json({ ok: true });
  if ((h.get("cookie") ?? "").includes("annee2027-exclu=1")) return NextResponse.json({ ok: true });
  const origine = h.get("origin") ?? h.get("referer") ?? "";
  if (!/^https:\/\/(www\.)?ton2027\.app(\/|$)/.test(origine)) return NextResponse.json({ ok: true });
  if (!h.get("accept-language")) return NextResponse.json({ ok: true });
  // Les robots (prévisualisations de liens, crawlers) faussent les chiffres.
  if (/bot|crawl|spider|preview|facebookexternalhit|HeadlessChrome|Lighthouse|Playwright|Puppeteer|vercel|Claude\//i.test(req.headers.get("user-agent") ?? "")) {
    return NextResponse.json({ ok: true });
  }
  const { error } = await db().from("evenements").insert({
    visiteur,
    etape,
    source: court(b.source, 60),
    referent: court(b.referent, 120),
    utm_source: court(b.utm_source),
    utm_medium: court(b.utm_medium),
    utm_campaign: court(b.utm_campaign),
    utm_content: court(b.utm_content),
    appareil: court(b.appareil, 20),
  });
  if (error) console.error("Suivi", error.message);
  return NextResponse.json({ ok: true });
}
