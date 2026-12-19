"use client";
// Suivi anonyme du parcours : un id visiteur + la source de la 1re visite, gardés dans le navigateur.

const CLE_VISITEUR = "annee2027-visiteur";
const CLE_SOURCE = "annee2027-source";
const CLE_EXCLU = "annee2027-exclu";
const dejaEnvoye = new Set<string>();

export type Source = {
  source: string;
  referent: string;
  utm_source?: string;
  utm_medium?: string;
  utm_campaign?: string;
  utm_content?: string;
};

// Navigateurs de l'équipe (ouverture de /admin ou lien ?nosuivi=1) : jamais comptés.
export function exclure() {
  try {
    localStorage.setItem(CLE_EXCLU, "1");
  } catch {}
}

export function estExclu(): boolean {
  try {
    if (new URLSearchParams(location.search).has("nosuivi")) exclure();
    // Navigateurs pilotés (tests automatisés, captures Vercel, robots) : jamais comptés.
    if (navigator.webdriver || /HeadlessChrome|Lighthouse|Playwright|Puppeteer|vercel|bot|crawl|spider/i.test(navigator.userAgent)) return true;
    return localStorage.getItem(CLE_EXCLU) === "1";
  } catch {
    return false;
  }
}

export function idVisiteur(): string {
  if (estExclu()) return "exclu";
  try {
    let id = localStorage.getItem(CLE_VISITEUR);
    if (!id) {
      id = crypto.randomUUID();
      localStorage.setItem(CLE_VISITEUR, id);
    }
    return id;
  } catch {
    return "inconnu";
  }
}

function hote(url: string): string {
  try {
    return new URL(url).hostname.replace(/^www\./, "");
  } catch {
    return "";
  }
}

function classer(utm: string, ref: string, ua: string, ttclid: boolean): string {
  const s = `${utm} ${ref}`.toLowerCase();
  if (ttclid || s.includes("tiktok") || /musical_ly|bytedance|tiktok/i.test(ua)) return "tiktok";
  if (s.includes("instagram") || /instagram/i.test(ua)) return "instagram";
  if (s.includes("facebook") || s.includes("fb.") || /FBAN|FBAV/i.test(ua)) return "facebook";
  if (s.includes("snapchat") || /snapchat/i.test(ua)) return "snapchat";
  if (s.includes("google")) return "google";
  if (s.includes("youtube")) return "youtube";
  if (s.includes("pinterest")) return "pinterest";
  if (s.includes("t.co") || s.includes("twitter") || s.includes("x.com")) return "x";
  if (utm) return utm.toLowerCase();
  if (ref) return ref;
  return "direct";
}

// Première visite = source retenue (on ne l'écrase pas aux visites suivantes).
function sourceVisiteur(): Source {
  try {
    const gardee = localStorage.getItem(CLE_SOURCE);
    if (gardee) return JSON.parse(gardee);
  } catch {}
  const p = new URLSearchParams(location.search);
  let referent = hote(document.referrer);
  if (referent === location.hostname.replace(/^www\./, "")) referent = "";
  const s: Source = {
    referent,
    utm_source: p.get("utm_source") ?? undefined,
    utm_medium: p.get("utm_medium") ?? undefined,
    utm_campaign: p.get("utm_campaign") ?? undefined,
    utm_content: p.get("utm_content") ?? undefined,
    source: classer(p.get("utm_source") ?? "", referent, navigator.userAgent, p.has("ttclid")),
  };
  try {
    localStorage.setItem(CLE_SOURCE, JSON.stringify(s));
  } catch {}
  return s;
}

export function suivre(etape: string) {
  if (typeof window === "undefined" || dejaEnvoye.has(etape) || estExclu()) return;
  dejaEnvoye.add(etape);
  const corps = JSON.stringify({
    visiteur: idVisiteur(),
    etape,
    appareil: /Mobi|Android|iPhone/i.test(navigator.userAgent) ? "mobile" : "ordinateur",
    ...sourceVisiteur(),
  });
  try {
    if (navigator.sendBeacon?.("/api/suivi", new Blob([corps], { type: "application/json" }))) return;
  } catch {}
  fetch("/api/suivi", { method: "POST", body: corps, keepalive: true, headers: { "content-type": "application/json" } }).catch(() => {});
}
