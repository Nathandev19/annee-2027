// Faux Stripe, Supabase, OpenAI, Resend et Buffer, en mémoire, sur un seul serveur local.
// Ils imitent seulement ce que le site utilise. Si le site se sert d'une nouvelle fonction
// d'un de ces services, une erreur « non imité » le dit : complète alors ce fichier.
import { randomUUID } from "node:crypto";
import http from "node:http";
import { readFileSync } from "node:fs";
import Stripe from "stripe";

const exemple = JSON.parse(readFileSync(new URL("../content/exemple.json", import.meta.url), "utf8")).contenu;
const attendre = (ms) => new Promise((ok) => setTimeout(ok, ms));

// Les 4 parties demandées à l'IA (voir PARTIES dans lib/report.ts), tirées du rapport d'exemple.
const choisir = (...cles) => Object.fromEntries(cles.map((c) => [c, exemple[c]]));
const PARTIES = {
  ouverture: choisir("titre", "accroche", "introduction", "anneePersonnelle", "motDeLAnnee", "datesCles", "messageFinal"),
  mois_1_6: { mois: exemple.mois.slice(0, 6) },
  mois_7_12: { mois: exemple.mois.slice(6, 12) },
  themes: choisir("amour", "argent", "energie", "moisCle", "aLacher", "aOser"),
};

const CLES_UNIQUES = { rapports: "session_id", evenements: "commande", publications: "id", releves: "publication_id,jour", lectures: "id" };
const DEFAUTS = {
  rapports: () => ({ statut: "en_cours", contenu: null, email_envoye: false, erreur: null }),
  publications: () => ({}),
  releves: () => ({}),
  lectures: () => ({ id: randomUUID() }),
  evenements: () => ({ source: null, referent: null, montant: null, commande: null, appareil: null }),
};

export async function demarrerFauxServices({ port, site, secretWebhook }) {
  const etat = {
    sessions: new Map(), // commandes Stripe
    tables: { rapports: [], evenements: [], publications: [], releves: [], lectures: [] },
    buffer: { canaux: [], posts: [], appels: 0, panne: false, brumeville: { canaux: [], posts: [] }, negoscore: { canaux: [], posts: [] }, sniper: { canaux: [], posts: [] } }, // un compte Buffer par projet, en plus du principal
    emails: [],
    contacts: [],
    appelsIA: [],
    nonImites: [],
    panneIA: null, // un prénom : la génération échoue pour cette personne
  };
  const url = `http://127.0.0.1:${port}`;

  // Comme Stripe : événement signé, envoyé au webhook du site.
  async function envoyerWebhook(id) {
    const s = etat.sessions.get(id);
    const corps = JSON.stringify({ id: `evt_${id}`, object: "event", type: "checkout.session.completed", data: { object: s } });
    const signature = Stripe.webhooks.generateTestHeaderString({ payload: corps, secret: secretWebhook });
    return fetch(`${site}/api/stripe-webhook`, { method: "POST", headers: { "stripe-signature": signature }, body: corps });
  }
  function payer(id, emailSaisi) {
    const s = etat.sessions.get(id);
    s.payment_status = "paid";
    s.status = "complete";
    s.customer_details = { email: emailSaisi || s.customer_email };
    return envoyerWebhook(id);
  }

  function stripe(req, chemin, corps) {
    if (req.method === "POST" && chemin === "/v1/checkout/sessions") {
      const p = Object.fromEntries(new URLSearchParams(corps));
      const id = `cs_test_${etat.sessions.size + 1}${Math.random().toString(36).slice(2, 10)}`;
      const metadata = {};
      for (const [k, v] of Object.entries(p)) {
        const m = /^metadata\[(.+)\]$/.exec(k);
        if (m) metadata[m[1]] = v;
      }
      const s = {
        id, object: "checkout.session", url: `${url}/payer/${id}`, payment_status: "unpaid", status: "open",
        customer_email: p.customer_email, customer_details: null, metadata,
        amount_total: Number(p["line_items[0][price_data][unit_amount]"]) * Number(p["line_items[0][quantity]"]),
        success_url: p.success_url, cancel_url: p.cancel_url, parametres: p,
      };
      etat.sessions.set(id, s);
      return [200, s];
    }
    const m = /^\/v1\/checkout\/sessions\/(\w+)$/.exec(chemin);
    if (req.method === "GET" && m) {
      const s = etat.sessions.get(m[1]);
      return s ? [200, s] : [404, { error: { type: "invalid_request_error", message: "No such checkout.session" } }];
    }
  }

  function supabase(req, chemin, params, corps) {
    const nom = chemin.split("/").pop();
    const table = etat.tables[nom];
    if (!table) return;
    const filtres = [];
    for (const [k, v] of params) {
      if (["select", "order", "limit", "offset", "on_conflict", "columns"].includes(k)) continue;
      const [, op, valeur] = /^(eq|gte)\.(.*)$/s.exec(v) ?? [];
      if (!op) return;
      filtres.push((l) => (op === "eq" ? String(l[k]) === valeur : String(l[k]) >= valeur));
    }
    const lignes = table.filter((l) => filtres.every((f) => f(l)));
    const prefer = req.headers.prefer ?? "";
    if (req.method === "GET") {
      const [colonne, sens] = (params.get("order") ?? "").split(".");
      if (colonne) lignes.sort((a, b) => String(a[colonne]).localeCompare(String(b[colonne])) * (sens === "desc" ? -1 : 1));
      const debut = Number(params.get("offset") ?? 0);
      return [200, lignes.slice(debut, debut + Number(params.get("limit") ?? 1000))];
    }
    if (req.method === "POST") {
      const cle = CLES_UNIQUES[nom];
      if (cle === params.get("on_conflict") && prefer.includes("merge-duplicates")) {
        const identite = (l) => cle.split(",").map((c) => l[c]).join("|");
        for (const l of [JSON.parse(corps)].flat()) {
          const deja = table.find((x) => identite(x) === identite(l));
          if (deja) Object.assign(deja, l);
          else table.push({ ...l });
        }
        return [201, undefined];
      }
      const ajout = { ...DEFAUTS[nom](), cree_le: new Date().toISOString(), ...JSON.parse(corps) };
      if (ajout[cle] != null && table.some((l) => l[cle] === ajout[cle])) {
        if (prefer.includes("ignore-duplicates") && params.get("on_conflict") === cle) return [201, []];
        return [409, { code: "23505", message: "duplicate key value violates unique constraint" }];
      }
      table.push(ajout);
      return [201, prefer.includes("return=representation") ? (req.headers.accept?.includes("vnd.pgrst.object") ? ajout : [ajout]) : undefined];
    }
    if (req.method === "PATCH") {
      for (const l of lignes) Object.assign(l, JSON.parse(corps));
      return prefer.includes("return=representation") ? [200, lignes] : [204, undefined];
    }
  }

  // Buffer parle GraphQL : on reconnaît la question à ce qu'elle demande.
  function buffer(req, corps) {
    const { query, variables } = JSON.parse(corps);
    etat.buffer.appels++;
    // Chaque clé ouvre son compte, avec son espace à lui. La panne ne touche que le compte principal.
    const projet = /^Bearer verification-(brumeville|negoscore|sniper)$/.exec(req.headers.authorization)?.[1];
    if (!projet && req.headers.authorization !== "Bearer verification") return [401, { errors: [{ message: "Unauthorized" }] }];
    const compte = projet ? etat.buffer[projet] : etat.buffer;
    const org = projet ? `org-${projet}` : "org";
    if (etat.buffer.panne && !projet) return [200, { errors: [{ message: "panne simulée" }] }];
    if (query.includes("organizations")) return [200, { data: { account: { organizations: [{ id: org }] } } }];
    if (variables.organizationId !== org) return;
    if (query.includes("channels(")) return [200, { data: { channels: compte.canaux } }];
    const statut = /status: \[(\w+)\]/.exec(query)?.[1];
    if (!statut) return;
    // Deux par page, pour vérifier que le site va chercher la suite.
    const liste = compte.posts.filter((p) => (p.sentAt ? "sent" : "scheduled") === statut);
    const debut = Number(variables.after ?? 0);
    return [200, { data: { posts: { edges: liste.slice(debut, debut + 2).map((node) => ({ node })), pageInfo: { hasNextPage: debut + 2 < liste.length, endCursor: String(debut + 2) } } } }];
  }

  async function openai(corps) {
    const b = JSON.parse(corps);
    const partie = b.text?.format?.name;
    if (!PARTIES[partie]) return;
    etat.appelsIA.push({ partie, consigne: b.input, instructions: b.instructions });
    await attendre(600); // laisse voir la page d'attente
    if (etat.panneIA && b.input.includes(`Prénom : ${etat.panneIA}\n`)) return [400, { error: { message: "panne simulée", type: "invalid_request_error" } }];
    return [200, {
      id: "resp_test", object: "response", status: "completed", model: b.model,
      output: [{ id: "msg_test", type: "message", role: "assistant", status: "completed", content: [{ type: "output_text", text: JSON.stringify(PARTIES[partie]), annotations: [] }] }],
    }];
  }

  const serveur = http.createServer(async (req, res) => {
    const u = new URL(req.url, url);
    const morceaux = [];
    for await (const m of req) morceaux.push(m);
    const corps = Buffer.concat(morceaux).toString("utf8");
    const page = (html) => res.writeHead(200, { "content-type": "text/html; charset=utf-8" }).end(html);
    const aller = (ou) => res.writeHead(303, { location: ou }).end();
    try {
      // Fausse page de paiement Stripe.
      const paiement = /^\/payer\/(\w+)$/.exec(u.pathname);
      if (paiement) {
        const s = etat.sessions.get(paiement[1]);
        if (req.method === "POST") {
          await payer(s.id, new URLSearchParams(corps).get("email"));
          return aller(s.success_url.replace("{CHECKOUT_SESSION_ID}", s.id));
        }
        return page(`<h1>Faux Stripe</h1><p id="montant">${s.amount_total}</p><form method="post"><input name="email" value="${s.customer_email ?? ""}"><button>Payer</button></form><a href="${s.cancel_url}">Annuler</a>`);
      }
      let rep;
      if (u.pathname.startsWith("/v1/checkout/")) rep = stripe(req, u.pathname, corps);
      else if (u.pathname.startsWith("/rest/v1/")) rep = supabase(req, u.pathname, u.searchParams, corps);
      else if (u.pathname === "/buffer") rep = buffer(req, corps);
      else if (u.pathname === "/openai/responses") rep = await openai(corps);
      else if (u.pathname === "/resend/emails") {
        const id = `email_test_${etat.emails.length + 1}`;
        etat.emails.push({ ...JSON.parse(corps), id });
        rep = [200, { id }];
      } else if (/^\/resend\/emails\/\w+\/cancel$/.test(u.pathname)) {
        const id = u.pathname.split("/")[3];
        const e = etat.emails.find((x) => x.id === id);
        if (e?.scheduled_at && !e.annule) e.annule = true;
        rep = [200, { object: "email", id }];
      } else if (u.pathname === "/resend/contacts") {
        const id = `contact_test_${etat.contacts.length + 1}`;
        etat.contacts.push({ ...JSON.parse(corps), id });
        rep = [201, { object: "contact", id }];
      } else if (req.method === "PATCH" && u.pathname.startsWith("/resend/contacts/")) {
        const c = etat.contacts.find((x) => x.id === u.pathname.split("/")[3]);
        if (c) Object.assign(c, JSON.parse(corps));
        rep = c ? [200, { object: "contact", id: c.id }] : [404, { name: "not_found", message: "Contact not found" }];
      }
      if (!rep) {
        etat.nonImites.push(`${req.method} ${req.url}`);
        rep = [501, { message: `non imité : ${req.method} ${req.url}` }];
      }
      res.writeHead(rep[0], { "content-type": "application/json" }).end(rep[1] === undefined ? "" : JSON.stringify(rep[1]));
    } catch (e) {
      etat.nonImites.push(`${req.method} ${req.url} : ${e}`);
      res.writeHead(500, { "content-type": "application/json" }).end(JSON.stringify({ message: String(e) }));
    }
  });
  await new Promise((ok, ko) => serveur.once("error", ko).listen(port, "127.0.0.1", ok));
  return { url, etat, payer, envoyerWebhook, arreter: () => { serveur.closeAllConnections(); serveur.close(); } };
}
