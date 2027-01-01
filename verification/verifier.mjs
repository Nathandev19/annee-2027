// Vérification complète avant livraison : npm run verifier
// 1. règles de code + types + build ; 2. le vrai site, lancé en local contre de faux Stripe, Supabase,
// OpenAI, Resend et Buffer ; 3. les parcours d'un client, dont un achat entier dans un navigateur de téléphone.
// Aucune clé nécessaire, aucun service réel touché. Voir README.md dans ce dossier.
import { spawn } from "node:child_process";
import { createRequire } from "node:module";
import { mkdirSync, rmSync } from "node:fs";
import net from "node:net";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import assert from "node:assert/strict";
import { demarrerFauxServices } from "./faux-services.mjs";

const RACINE = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const CAPTURES = path.join(RACINE, "verification", "captures");
const rapide = process.argv.includes("--sans-build"); // réutilise le dernier build de la vérification
const require = createRequire(import.meta.url);

function chargerPlaywright() {
  for (const nom of ["playwright", "@playwright/test"]) {
    try {
      return require(nom);
    } catch {}
  }
  console.error("Playwright est introuvable. Il est déjà installé dans les sessions Claude dans le cloud ; ailleurs : npm i -g playwright && npx playwright install chromium, puis NODE_PATH=$(npm root -g).");
  process.exit(2);
}
const { chromium, devices } = chargerPlaywright();

const portLibre = () =>
  new Promise((ok, ko) => {
    const s = net.createServer().once("error", ko).listen(0, "127.0.0.1", () => {
      const { port } = s.address();
      s.close(() => ok(port));
    });
  });

function lancer(nom, bin, args, env) {
  const debut = Date.now();
  return new Promise((ok, ko) => {
    const p = spawn(process.execPath, [path.join(RACINE, "node_modules", bin), ...args], { cwd: RACINE, env: { ...process.env, ...env } });
    let sortie = "";
    p.stdout.on("data", (d) => (sortie += d));
    p.stderr.on("data", (d) => (sortie += d));
    p.on("close", (code) => {
      if (code) return ko(new Error(`${nom} a échoué :\n${sortie}`));
      console.log(`✓ ${nom} (${Math.round((Date.now() - debut) / 1000)} s)`);
      ok();
    });
  });
}

// Le site est toujours testé sur ce port : l'adresse est figée dans le build.
const PORT_SITE = Number(process.env.PORT_VERIFICATION ?? 3227);
const SITE = `http://localhost:${PORT_SITE}`;
const SECRET_WEBHOOK = "whsec_verification";
const MDP_ADMIN = "mot-de-passe-de-verification";
const PRIX = 699;

const ENV_SITE = {
  NEXT_TELEMETRY_DISABLED: "1",
  NEXT_PUBLIC_SITE_URL: SITE,
  PRIX_CENTIMES: String(PRIX),
  LEGAL_NOM: "Vendeur Test", LEGAL_SIRET: "00000000000000", LEGAL_ADRESSE: "1 rue du Test", LEGAL_EMAIL: "contact@exemple.test",
};

let echecs = 0;
async function controle(nom, fn) {
  const debut = Date.now();
  try {
    await fn();
    console.log(`✓ ${nom} (${((Date.now() - debut) / 1000).toFixed(1)} s)`);
  } catch (e) {
    echecs++;
    console.log(`✗ ${nom}\n    ${String(e?.stack ?? e).split("\n").slice(0, 8).join("\n    ")}`);
  }
}
async function jusqua(quoi, fn, ms = 15000) {
  const fin = Date.now() + ms;
  for (;;) {
    const r = await fn();
    if (r) return r;
    if (Date.now() > fin) throw new Error(`Rien après ${ms / 1000} s : ${quoi}`);
    await new Promise((ok) => setTimeout(ok, 100));
  }
}

async function principal() {
  const env = { ...ENV_SITE };
  if (!rapide) {
    await Promise.all([
      lancer("Règles de code (oxlint)", "oxlint/bin/oxlint", ["--deny-warnings"], {}),
      lancer("Build du site, types compris", "next/dist/bin/next", ["build"], env),
    ]);
  }

  const portFaux = await portLibre();
  const faux = await demarrerFauxServices({ port: portFaux, site: SITE, secretWebhook: SECRET_WEBHOOK });
  const { etat } = faux;
  let journal = "";
  const serveur = spawn(process.execPath, [path.join(RACINE, "node_modules/next/dist/bin/next"), "start", "-p", String(PORT_SITE)], {
    cwd: RACINE,
    env: {
      ...process.env,
      ...env,
      NODE_OPTIONS: `--import ${pathToFileURL(path.join(RACINE, "verification/coupe-reseau.mjs"))}`,
      FAUX_SERVICES_URL: faux.url,
      STRIPE_SECRET_KEY: "sk_test_verification",
      STRIPE_WEBHOOK_SECRET: SECRET_WEBHOOK,
      SUPABASE_URL: faux.url,
      SUPABASE_SERVICE_ROLE_KEY: "verification",
      OPENAI_API_KEY: "verification",
      OPENAI_BASE_URL: `${faux.url}/openai`,
      RESEND_API_KEY: "re_verification",
      RESEND_BASE_URL: `${faux.url}/resend`,
      EMAIL_EXPEDITEUR: "Test <test@exemple.test>",
      BUFFER_API_KEY: "verification",
      BUFFER_API_KEY_BRUMEVILLE: "verification-brumeville",
      BUFFER_API_KEY_NEGOSCORE: "verification-negoscore",
      BUFFER_API_KEY_SNIPER: "verification-sniper",
      BUFFER_API_URL: `${faux.url}/buffer`,
      ADMIN_MOT_DE_PASSE: MDP_ADMIN,
      VERCEL_ENV: "",
    },
  });
  serveur.stdout.on("data", (d) => (journal += d));
  serveur.stderr.on("data", (d) => (journal += d));
  let arrete = false;
  serveur.on("close", () => (arrete = true));

  let navigateur;
  try {
    await jusqua("démarrage du site", async () => {
      if (arrete) throw new Error("Le site ne démarre pas (port déjà pris ?)");
      return fetch(`${SITE}/cgv`).then((r) => r.ok, () => false);
    }, 20000);
    navigateur = await chromium.launch();
    rmSync(CAPTURES, { recursive: true, force: true });
    mkdirSync(CAPTURES, { recursive: true });
    // Chaque parcours a ses propres clients et commandes : ils peuvent tourner en même temps.
    await Promise.all([
      controle("Pages publiques", () => pagesPubliques()),
      controle("Portrait offert dès l'appui sur le signe, pour les 12 signes", () => portraits(navigateur)),
      controle("Achat complet sur téléphone : quiz, paiement, rapport, PDF, email", () => achatComplet(navigateur, faux)),
      controle("Paiement annulé : le client retrouve son résultat", () => paiementAnnule(navigateur, faux)),
      controle("Aperçu offert par email", () => cadeau(navigateur, faux)),
      controle("Commandes invalides ou non payées refusées", () => refus(faux)),
      controle("Webhook Stripe reçu deux fois : un seul rapport, un seul email, une seule vente", () => doubleWebhook(faux)),
      controle("Panne de l'IA : la commande est relancée et livrée", () => panneIA(faux)),
      controle("Suivi du trafic : seuls les vrais visiteurs comptent", () => suivi(faux)),
      controle("Page admin protégée par mot de passe", () => admin(navigateur)),
    ]);
    // Après les autres : ce contrôle écrit des visites et des ventes passées.
    await controle("Tableau de bord : vues, visiteurs, ventes, calendrier", () => tableau(navigateur, faux));
    await controle("Aucun appel à un service non prévu", async () => {
      assert.deepEqual(etat.nonImites, []);
      assert.ok(!journal.includes("sortie réseau bloquée"), "le site a tenté de joindre internet");
    });
  } finally {
    await navigateur?.close();
    serveur.kill();
    faux.arreter();
  }
  if (echecs) {
    console.log(`\n${echecs} contrôle(s) en échec. Journal du site :\n${journal.slice(-4000)}`);
    process.exitCode = 1;
  } else {
    console.log(`\nTout est bon. Captures à regarder : verification/captures/`);
  }
}

// --- Parcours ---

async function ouvrir(navigateur) {
  const contexte = await navigateur.newContext({ ...devices["iPhone 13"], defaultBrowserType: undefined, locale: "fr-FR", acceptDownloads: true });
  const page = await contexte.newPage();
  const erreurs = [];
  page.on("pageerror", (e) => erreurs.push(String(e)));
  page.on("console", (m) => m.type() === "error" && erreurs.push(m.text()));
  return { contexte, page, erreurs };
}

async function faireLeQuiz(page, prenom) {
  await page.goto(SITE);
  await page.getByRole("button", { name: /Poissons/ }).click();
  await page.getByRole("heading", { name: "Poissons en 2027" }).waitFor();
  await page.getByRole("button", { name: "Voir mon mois de l'amour" }).click();
  await page.getByRole("heading", { name: "Poissons, quelle est ta date de naissance ?" }).waitFor();
  assert.equal(await page.getByPlaceholder("Ton prénom").count(), 0, "le prénom est demandé avant la date");
  await page.getByLabel(/Date de naissance/).fill("31022001"); // le 31 février n'existe pas
  await page.getByRole("button", { name: "Continuer" }).click();
  await page.getByText("Écris ta date comme ça").waitFor();
  await page.getByLabel(/Date de naissance/).fill("14032001");
  await page.getByRole("button", { name: "Continuer" }).click();
  // Le signe touché est le bon : on passe directement aux questions, toutes sur l'amour.
  await page.getByRole("heading", { name: "Côté cœur, tu en es où ?" }).waitFor();
  assert.equal(await page.locator(".hero").isVisible(), false, "le titre de l'accueil reste affiché pendant le quiz");
  await page.getByRole("button", { name: "Célibataire" }).click();
  await page.getByRole("button", { name: "Rencontrer quelqu'un" }).click();
  await page.getByRole("heading", { name: "Quand quelqu'un te plaît, tu fais quoi ?" }).waitFor();
  await page.getByRole("button", { name: "J'attends un signe" }).click();
  await page.getByRole("button", { name: "Voir mon mois de l'amour" }).click();
  await page.getByText("Écris ton prénom, ou passe cette étape").waitFor();
  await page.getByPlaceholder("Ton prénom").fill(prenom);
  await page.getByRole("button", { name: "Voir mon mois de l'amour" }).click();
  await page.getByRole("heading", { name: `${prenom}, voici ton mois de l'amour` }).waitFor();
}

async function commander(page, email) {
  const offre = page.locator("#commande");
  const ouvrir = offre.getByRole("button", { name: /Découvrir mes dates/ });
  if (await ouvrir.count()) {
    assert.match(await ouvrir.innerText(), /6,99\s€/, "le prix affiché n'est pas 6,99 €");
    await ouvrir.click();
  }
  const accord = offre.locator("input[name=accord]");
  assert.equal(await accord.isChecked(), false, "la case doit être décochée par défaut");
  await accord.check();
  const bouton = offre.getByRole("button", { name: /Payer/ });
  assert.match(await bouton.innerText(), /6,99\s€/, "le prix affiché n'est pas 6,99 €");
  await bouton.click();
  await page.getByRole("heading", { name: "Faux Stripe" }).waitFor();
  assert.equal(await page.locator("#montant").innerText(), String(PRIX), "le montant envoyé à Stripe n'est pas le prix affiché");
  await page.locator("input[name=email]").fill(email); // l'adresse se donne chez Stripe
}

async function achatComplet(navigateur, { etat }) {
  const { contexte, page, erreurs } = await ouvrir(navigateur);
  await faireLeQuiz(page, "Zoé");
  // Née le 14 mars 2001 : mai pour l'amour. L'offre doit être visible vite, sans barre d'achat avant elle.
  assert.equal((await page.locator(".resultat .carte-nom-mois").innerText()).toLowerCase(), "mai");
  assert.match(await page.locator(".resultat").innerText(), /Tu attends un signe de l'autre/, "la réponse du quiz n'est pas reprise");
  assert.match(await page.locator("#commande").innerText(), /provoquer une rencontre/, "l'offre ne répond pas à l'attente");
  assert.match(await page.locator(".dates-cachees .cle").innerText(), /\?\?\s*mai/, "le jour vendu doit être annoncé dans le mois du rapport");
  assert.equal(await page.locator(".dates-cachees li").count(), 5);
  assert.deepEqual((await page.locator(".dates-cachees").innerText()).match(/\d+/g), ["14"], "seul l'anniversaire se montre avant l'achat");
  const ecrans = await page.evaluate(() => (document.querySelector("#commande").getBoundingClientRect().top - document.querySelector(".resultat").getBoundingClientRect().top) / innerHeight);
  assert.ok(ecrans < 1.6, `l'offre est à ${ecrans.toFixed(1)} écrans du haut de l'aperçu`);
  // Le prix et le bouton doivent tenir sur le même écran que le début de l'offre, sans formulaire avant eux.
  const bas = await page.evaluate(() => (document.querySelector("#achat .bouton").getBoundingClientRect().bottom - document.querySelector("#commande").getBoundingClientRect().top) / innerHeight);
  assert.ok(bas < 1, `le bouton d'achat finit à ${bas.toFixed(2)} écran du début de l'offre`);
  assert.equal(await page.locator("#achat input:visible").count(), 0, "un champ est demandé avant l'appui sur le bouton");
  const longueur = await page.evaluate(() => document.querySelector(".resultat").offsetHeight / innerHeight);
  assert.ok(longueur < 5.6, `l'aperçu fait ${longueur.toFixed(1)} écrans`);
  assert.equal(await page.locator(".barre-achat").count(), 0, "la barre d'achat apparaît avant l'offre");
  await page.screenshot({ path: path.join(CAPTURES, "1-resultat.png"), fullPage: true });
  await page.locator(".pages-rapport").scrollIntoViewIfNeeded();
  await page.getByText(/Tes mois forts :/).scrollIntoViewIfNeeded();
  await page.locator(".barre-achat").waitFor();
  await page.locator("#cadeau").scrollIntoViewIfNeeded();
  await page.locator(".barre-achat").waitFor({ state: "detached" });
  // Bouton touché trop tôt : la personne voit ce qui manque.
  await page.locator("#commande").getByRole("button", { name: /Découvrir mes dates/ }).click();
  await page.locator("#commande").getByRole("button", { name: /Payer/ }).click();
  await page.getByText("Coche la case pour continuer").waitFor();
  await page.locator("#commande").screenshot({ path: path.join(CAPTURES, "1-commande.png") });
  await commander(page, "zoe@exemple.test");
  await page.getByRole("button", { name: "Payer" }).click();
  await page.getByRole("heading", { name: "Ton rapport s'écrit" }).waitFor();
  await page.locator("article.rapport").waitFor({ timeout: 30000 });
  const texte = await page.locator("article.rapport").innerText();
  for (const mois of ["Janvier", "Juin", "Juillet", "Décembre"]) assert.match(texte, new RegExp(mois, "i"), `${mois} manque dans le rapport`);
  assert.match(texte, /Ta date à retenir/, "la partie sur le mois clé manque");
  await page.screenshot({ path: path.join(CAPTURES, "2-rapport.png"), fullPage: true });

  const id = page.url().split("/").pop();
  const pdf = await fetch(`${SITE}/api/pdf/${id}`);
  const octets = Buffer.from(await pdf.arrayBuffer());
  assert.equal(pdf.status, 200);
  assert.ok(octets.subarray(0, 5).toString() === "%PDF-" && octets.length > 20000, "le PDF est vide ou abîmé");
  await page.getByRole("button", { name: "Enregistrer mon rapport en PDF" }).waitFor();

  const s = etat.sessions.get(id);
  assert.equal(s.parametres["line_items[0][price_data][currency]"], "eur");
  assert.deepEqual([s.metadata.envie, s.metadata.situation, s.metadata.attente, s.metadata.approche], ["amour", "celibataire", "rencontrer", "attendre"]);
  assert.ok(s.metadata.renonciation_retractation, "la preuve de renonciation à la rétractation manque");
  const email = await jusqua("email du rapport", () => etat.emails.find((e) => e.to === "zoe@exemple.test"));
  assert.ok(email.html.includes(`${SITE}/rapport/${id}`), "le lien du rapport manque dans l'email");
  assert.equal(email.attachments?.length, 1, "le PDF n'est pas joint à l'email");
  const appels = etat.appelsIA.filter((a) => a.consigne.includes("Prénom : Zoé\n"));
  assert.equal(appels.length, 4, "le rapport doit être écrit une seule fois, en 4 parties");
  assert.match(appels[0].consigne, /attend surtout ceci de 2027 : rencontrer quelqu'un[\s\S]*attend un signe de l'autre/);
  for (const a of appels) assert.match(a.consigne, /Son mois de l'amour est mai/, "le mois vendu n'est pas transmis à l'IA");
  assert.match(appels[0].instructions, /divertissement/);
  const { contenu } = etat.tables.rapports.find((r) => r.session_id === id);
  assert.equal(contenu.moisCle.mois, "mai", "le rapport livré ne parle pas du mois annoncé");
  assert.ok(contenu.datesCles.some((d) => d.date === contenu.moisCle.date) && contenu.moisCle.date.endsWith("mai"), "les dates du rapport ne concordent pas");
  assert.deepEqual(erreurs, [], "erreurs dans le navigateur");
  await contexte.close();
}

async function paiementAnnule(navigateur, { etat }) {
  const { contexte, page, erreurs } = await ouvrir(navigateur);
  await faireLeQuiz(page, "Inès");
  await commander(page, "ines@exemple.test");
  await page.getByRole("link", { name: "Annuler" }).click();
  await page.getByText("Paiement annulé").waitFor();
  await page.getByRole("heading", { name: /Inès, voici ton mois/ }).waitFor();
  assert.ok(!etat.tables.rapports.some((r) => r.prenom === "Inès"), "un rapport a été créé sans paiement");
  assert.deepEqual(erreurs, [], "erreurs dans le navigateur");
  await contexte.close();
}

async function cadeau(navigateur, { etat }) {
  const { contexte, page, erreurs } = await ouvrir(navigateur);
  await faireLeQuiz(page, "Maya");
  const bloc = page.locator("form.cadeau");
  await bloc.getByLabel("Ton email").fill("maya@exemple.test");
  await bloc.getByRole("button", { name: "Recevoir mon aperçu gratuit" }).click();
  await page.getByText("C'est envoyé").waitFor();
  const [relance, email] = etat.emails.filter((e) => e.to === "maya@exemple.test");
  assert.ok(relance.scheduled_at && !email.scheduled_at, "la relance doit être programmée, le cadeau envoyé tout de suite");
  assert.match(email.html, /c'est <strong>mai/);
  assert.match(email.html, /6,99 €/);
  assert.match(email.html, /divertissement/);
  assert.match(email.html, /stop/, "le moyen de se désinscrire manque");
  await jusqua("contact Resend", () => etat.contacts.some((c) => c.email === "maya@exemple.test"));

  // Le lien de l'email rouvre l'offre dans un navigateur neuf, et un achat annule la relance.
  const lien = (e) => /href="([^"]+#offre=[^"]+)"/.exec(e.html)[1].replaceAll("&amp;", "&");
  assert.ok(!/maya|2001/i.test(lien(email).split("#")[0]), "des données personnelles sont dans la partie visible du lien");
  const autre = await ouvrir(navigateur);
  await autre.page.goto(lien(email));
  await autre.page.getByRole("heading", { name: "Maya, voici ton mois de l'amour" }).waitFor();
  assert.ok(!autre.page.url().includes("#offre"), "les réponses restent dans l'adresse");
  assert.match(await autre.page.locator("#commande").innerText(), /provoquer une rencontre/, "le lien de l'email perd les réponses");
  await commander(autre.page, "maya@exemple.test");
  await autre.page.getByRole("button", { name: "Payer" }).click();
  await jusqua("relance annulée après l'achat", () => relance.annule);
  await autre.contexte.close();

  // Un lien envoyé avant le nouveau quiz (envie « argent », sans les nouvelles réponses) doit encore ouvrir la bonne offre.
  const vieux = await ouvrir(navigateur);
  await vieux.page.goto(`${SITE}/#offre=${Buffer.from(JSON.stringify(["Lou", "2001-03-14", "argent", "couple", ""])).toString("base64url")}`);
  await vieux.page.getByRole("heading", { name: "Lou, voici ton mois de l'amour" }).waitFor();
  assert.match(await vieux.page.locator(".dates-cachees .cle").innerText(), /mars/);
  await vieux.contexte.close();

  // Signe inconnu : la date le révèle. En couple, les questions changent.
  const couple = await ouvrir(navigateur);
  await couple.page.goto(SITE);
  await couple.page.getByRole("button", { name: "Je ne connais pas mon signe" }).click();
  await couple.page.getByLabel(/Date de naissance/).fill("2002-11-05"); // remplissage automatique du téléphone
  assert.equal(await couple.page.getByLabel(/Date de naissance/).inputValue(), "05 / 11 / 2002");
  await couple.page.getByRole("button", { name: "Continuer" }).click();
  await couple.page.getByRole("heading", { name: "Tu es Scorpion" }).waitFor();
  await couple.page.getByRole("button", { name: "Voir la suite" }).click();
  await couple.page.getByRole("button", { name: "En couple" }).click();
  await couple.page.getByRole("button", { name: "Mieux nous parler" }).click();
  await couple.page.getByRole("heading", { name: "Pour montrer que tu aimes, tu fais quoi ?" }).waitFor();
  await couple.page.getByRole("button", { name: "Je rends service" }).click();
  // Recharger la page au milieu du quiz ne fait pas recommencer, et le prénom peut se passer.
  await couple.page.getByPlaceholder("Ton prénom").waitFor();
  await couple.page.reload();
  await couple.page.getByRole("button", { name: "Passer, sans prénom" }).click();
  await couple.page.getByRole("heading", { name: "Voici ton mois de l'amour" }).waitFor();
  await couple.page.getByText("Comment mieux vous parler").waitFor();
  assert.equal((await couple.page.locator(".resultat .carte-haut").innerText()).trim(), "2027");
  // Sans prénom, le rapport et l'email le demandent au dernier moment, jamais avant l'appui sur le bouton d'achat.
  assert.equal(await couple.page.locator("#achat input:visible").count(), 0, "un champ est demandé avant l'appui sur le bouton");
  await couple.page.locator("#commande").getByRole("button", { name: /Découvrir mes dates/ }).click();
  await couple.page.locator("#commande").getByRole("button", { name: /Payer/ }).click();
  await couple.page.getByText("Écris ton prénom pour continuer").waitFor();
  await couple.page.locator("#commande").getByLabel("Ton prénom").fill("Sam");
  await commander(couple.page, "sam@exemple.test");
  assert.equal(etat.sessions.get(couple.page.url().split("/").pop()).metadata.prenom, "Sam");
  await couple.page.getByRole("link", { name: "Annuler" }).click();
  await couple.page.getByRole("heading", { name: "Sam, voici ton mois de l'amour" }).waitFor();

  const discret = await ouvrir(navigateur);
  await discret.page.goto(`${SITE}/?signe=scorpion`);
  await discret.page.getByRole("button", { name: "Voir mon mois de l'amour" }).click();
  await discret.page.getByLabel(/Date de naissance/).fill("05112002");
  await discret.page.getByRole("button", { name: "Continuer" }).click();
  for (const choix of ["Célibataire", "Rencontrer quelqu'un", "J'attends un signe", "Passer, sans prénom"]) await discret.page.getByRole("button", { name: choix }).click();
  const gratuit = discret.page.locator("form.cadeau");
  await gratuit.getByLabel("Ton prénom").fill("Noa");
  await gratuit.getByLabel("Ton email").fill("noa@exemple.test");
  await gratuit.getByRole("button", { name: "Recevoir mon aperçu gratuit" }).click();
  await discret.page.getByText("C'est envoyé").waitFor();
  assert.ok(etat.emails.some((e) => e.to === "noa@exemple.test" && /Noa/.test(e.subject)), "l'email gratuit perd le prénom");
  assert.deepEqual(discret.erreurs, [], "erreurs dans le navigateur");
  await discret.contexte.close();
  assert.deepEqual(couple.erreurs, [], "erreurs dans le navigateur");
  await couple.contexte.close();

  // Désinscription : un bouton, jamais à la simple ouverture du lien.
  const { contexte: c2, page: p2 } = await ouvrir(navigateur);
  const contact = etat.contacts.find((c) => c.email === "maya@exemple.test");
  relance.annule = false;
  await p2.goto(/href="([^"]+desinscription[^"]+)"/.exec(email.html)[1]);
  await p2.getByRole("button", { name: "Me désinscrire" }).waitFor();
  assert.equal(contact.unsubscribed, false);
  await p2.getByRole("button", { name: "Me désinscrire" }).click();
  await p2.getByText("Tu ne recevras plus d'emails").waitFor();
  assert.ok(contact.unsubscribed && relance.annule, "la désinscription ne coupe pas tout");
  await c2.close();
  assert.deepEqual(erreurs, [], "erreurs dans le navigateur");
  await contexte.close();
}

// Le cadeau promis en haut de l'accueil : un appui sur n'importe quel signe donne son portrait, sans rien demander.
async function portraits(navigateur) {
  const { contexte, page, erreurs } = await ouvrir(navigateur);
  await page.goto(SITE);
  await page.screenshot({ path: path.join(CAPTURES, "0-accueil.png") });
  const signes = await page.locator(".signe-nom").allInnerTexts();
  assert.equal(signes.length, 12);
  const phrases = new Set();
  for (const signe of signes) {
    await page.locator(".signe-btn").filter({ hasText: signe }).click();
    await page.getByRole("heading", { name: `${signe} en 2027` }).waitFor();
    phrases.add(await page.locator(".portrait-phrase").innerText());
    if (signe === "Scorpion") {
      await page.screenshot({ path: path.join(CAPTURES, "0-portrait.png") });
    }
    // Le bouton doit se voir sans défiler : c'est là que partait un tiers des lecteurs du portrait.
    await page.waitForTimeout(700);
    const bas = await page.getByRole("button", { name: "Voir mon mois de l'amour" }).evaluate((b) => b.getBoundingClientRect().bottom / innerHeight);
    assert.ok(bas < 0.95, `${signe} : le bouton finit à ${bas.toFixed(2)} écran`);
    assert.equal(await page.locator("input").count(), 0, "le portrait demande une information");
    await page.getByRole("button", { name: "Voir un autre signe" }).click();
  }
  assert.equal(phrases.size, 12, "deux signes ont le même portrait");
  await page.locator(".signe-btn").filter({ hasText: "Lion" }).click();
  await page.reload();
  await page.getByRole("heading", { name: "Lion en 2027" }).waitFor();
  await page.goto(`${SITE}/?signe=scorpion`);
  await page.getByRole("heading", { name: "Scorpion en 2027" }).waitFor();
  assert.deepEqual(erreurs, [], "erreurs dans le navigateur");
  await contexte.close();
}

async function pagesPubliques() {
  const lire = async (chemin) => {
    const r = await fetch(SITE + chemin);
    assert.equal(r.status, 200, `${chemin} répond ${r.status}`);
    return r.text();
  };
  const [accueil, signe, exemple, cgv] = await Promise.all(["/", "/?signe=scorpion", "/exemple", "/cgv", "/mentions-legales"].map(lire));
  // Google coupe la publication sur YouTube si ces deux pages disparaissent.
  assert.match(await lire("/brumeville"), /Brumeville Publication/);
  assert.match(await lire("/brumeville/confidentialite"), /API YouTube/);
  assert.match(accueil, /Divertissement fondé sur l(&#x27;|')astrologie/, "la mention divertissement manque sur l'accueil");
  assert.match(accueil, /6,99 €/);
  assert.match(signe, /Scorpion<\/span>, quel est ton mois de l(&#x27;|')amour en 2027/);
  assert.match(exemple, /personnage fictif/);
  assert.match(cgv, /6,99 €/);
}

async function creerCommande({ etat }, prenom, extra = {}) {
  const corps = new URLSearchParams({ prenom, date_naissance: "1998-11-02", email: `${prenom.toLowerCase()}@exemple.test`, accord: "on", envie: "amour", situation: "", visiteur: `visiteur-${prenom}`, ...extra });
  const r = await fetch(`${SITE}/api/checkout`, { method: "POST", body: corps, redirect: "manual" });
  const ou = r.headers.get("location") ?? "";
  return { statut: r.status, ou, session: etat.sessions.get(ou.split("/").pop()) };
}
const generer = (sessionId) =>
  fetch(`${SITE}/api/generate`, { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({ sessionId }) }).then((r) => r.json());

async function refus(faux) {
  assert.match((await creerCommande(faux, "Refus", { accord: "" })).ou, /erreur=formulaire/);
  const sansEmail = await creerCommande(faux, "Sansemail", { email: "pas-une-adresse" });
  assert.ok(sansEmail.session && !sansEmail.session.customer_email, "une adresse mal écrite doit être redemandée par Stripe");
  assert.match((await creerCommande(faux, "Refus", { date_naissance: "2001-02-31" })).ou, /erreur=date/);
  const { session } = await creerCommande(faux, "Impayé");
  assert.equal((await generer(session.id)).statut, "non_paye", "un rapport est livré sans paiement");
  assert.equal((await fetch(`${SITE}/api/pdf/${session.id}`)).status, 404);
  const fausse = await fetch(`${SITE}/api/stripe-webhook`, { method: "POST", headers: { "stripe-signature": "t=1,v1=faux" }, body: "{}" });
  assert.equal(fausse.status, 400, "un faux webhook Stripe est accepté");
}

async function doubleWebhook(faux) {
  const { etat } = faux;
  const { session } = await creerCommande(faux, "Double");
  await Promise.all([faux.payer(session.id), faux.envoyerWebhook(session.id), generer(session.id)]);
  await jusqua("email", () => etat.emails.some((e) => e.to === "double@exemple.test"));
  await faux.envoyerWebhook(session.id);
  await new Promise((ok) => setTimeout(ok, 1500)); // laisse le temps à un doublon d'apparaître
  assert.equal(etat.appelsIA.filter((a) => a.consigne.includes("Prénom : Double\n")).length, 4);
  assert.equal(etat.emails.filter((e) => e.to === "double@exemple.test").length, 1);
  const ventes = etat.tables.evenements.filter((e) => e.commande === session.id);
  assert.equal(ventes.length, 1);
  assert.equal(ventes[0].montant, PRIX);
  assert.equal(ventes[0].visiteur, "visiteur-Double");
}

async function panneIA(faux) {
  const { etat } = faux;
  etat.panneIA = "Panne";
  const { session } = await creerCommande(faux, "Panne");
  await faux.payer(session.id);
  const ligne = await jusqua("commande en erreur", () => etat.tables.rapports.find((r) => r.session_id === session.id && r.statut === "erreur"));
  assert.ok(!etat.emails.some((e) => e.to === "panne@exemple.test"));
  etat.panneIA = null;
  assert.equal((await generer(session.id)).statut, "pret", "la commande n'est pas relancée après une panne");
  assert.equal(ligne.contenu.mois.length, 12);
  await jusqua("email", () => etat.emails.some((e) => e.to === "panne@exemple.test"));
}

async function suivi({ etat }) {
  const NAVIGATEUR = { "content-type": "application/json", "accept-language": "fr-FR", "user-agent": "Mozilla/5.0 (iPhone) Safari" };
  const envoyer = (visiteur, entetes, etape = "accueil") =>
    fetch(`${SITE}/api/suivi`, { method: "POST", headers: { ...NAVIGATEUR, ...entetes }, body: JSON.stringify({ visiteur, etape, source: "tiktok" }) });
  const vraiSite = { origin: "https://ton2027.app" };
  await Promise.all([
    envoyer("vrai", vraiSite),
    envoyer("vrai-portrait", vraiSite, "portrait"),
    envoyer("vrai-offre", vraiSite, "offre"),
    envoyer("vrai-prix", vraiSite, "prix"),
    envoyer("ailleurs", { origin: "https://autre.exemple" }),
    envoyer("equipe", { ...vraiSite, cookie: "annee2027-exclu=1" }),
    envoyer("robot", { ...vraiSite, "user-agent": "HeadlessChrome" }),
    envoyer("inconnue", vraiSite, "etape-inventee"),
  ]);
  const vus = etat.tables.evenements.filter((e) => ["vrai", "vrai-portrait", "vrai-offre", "vrai-prix", "ailleurs", "equipe", "robot", "inconnue"].includes(e.visiteur));
  assert.deepEqual(vus.map((e) => e.visiteur).sort(), ["vrai", "vrai-offre", "vrai-portrait", "vrai-prix"]);
}

async function admin(navigateur) {
  const { contexte, page } = await ouvrir(navigateur);
  await page.goto(`${SITE}/admin`);
  const mdp = page.getByPlaceholder("Mot de passe");
  await mdp.fill("mauvais");
  await page.getByRole("button", { name: "Entrer" }).click();
  await page.getByText("Mauvais mot de passe").waitFor();
  assert.equal(await page.getByText("Chiffre d'affaires").count(), 0);
  await mdp.fill(MDP_ADMIN);
  await page.getByRole("button", { name: "Entrer" }).click();
  await page.getByText("Chiffre d'affaires").waitFor();
  await contexte.close();
}

// Trois jours de relevés, deux vidéos sorties, une programmée, une visite et une vente.
async function tableau(navigateur, { etat }) {
  const H = 3600000;
  const jour = (n) => new Intl.DateTimeFormat("fr-CA", { timeZone: "Europe/Paris" }).format(new Date(Date.now() + n * 24 * H));
  const instant = (n) => new Date(Date.now() + n * 24 * H).toISOString();
  const image = (c) => `data:image/svg+xml,${encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 9 16"><rect width="9" height="16" fill="${c}"/></svg>`)}`;
  const post = (id, texte, vues, quand, channelId = "c1", channelService = "tiktok") => ({
    id, text: texte, dueAt: instant(quand), sentAt: quand < 0 ? instant(quand) : null, channelId, channelService,
    assets: [{ thumbnail: image("#345"), source: `https://www.tiktok.com/@x/video/${id}` }],
    metrics: quand < 0 ? [{ type: "views", value: vues }, { type: "reactions", value: 3 }] : [],
    metricsUpdatedAt: quand < 0 ? instant(0) : null,
  });
  etat.buffer.canaux = [{ id: "c1", name: "ton.annee.2027" }, { id: "c2", name: "compte inconnu" }];
  etat.buffer.posts = [
    post("vieille", "La vieille vidéo #astro", 10500, -20),
    post("neuve", "La vidéo neuve 👀 #astro", 1200, -2),
    post("jumelle", "Sortie le même jour", 50, -2),
    post("inconnue", "Pas à moi", 77, -5, "c2"),
    post("bientot", "Tu es dans le top 3 ? Et les Poissons, on en parle en commentaire. #amour", 0, 1),
  ];
  // Brumeville a son propre compte Buffer, lu avec une autre clé.
  etat.buffer.brumeville.canaux = [{ id: "b1", name: "brumeville.fr" }, { id: "b2", name: "Brumeville" }];
  etat.buffer.brumeville.posts = [post("malo", "Dans ma ville, chaque enfant porte une lanterne. Et toi, tu penserais à qui ? #histoire", 249, -12, "b1")];
  const film = "https://buffer-media-uploads.s3.amazonaws.com/o/film";
  for (const id of ["bientot", "neuve"]) etat.buffer.posts.find((p) => p.id === id).assets = [{ thumbnail: `https://images.buffer.com/thumbnail/x?url=${encodeURIComponent(film)}`, source: film }];
  // Déjà relevées avant : la vieille à 10 000 vues depuis neuf jours, la neuve à 200 hier.
  etat.tables.releves.push(
    { publication_id: "vieille", jour: jour(-9), vues: 10000 },
    { publication_id: "vieille", jour: jour(-2), vues: 10000 },
    { publication_id: "neuve", jour: jour(-1), vues: 200 },
  );
  etat.tables.evenements = [
    { id: 1, visiteur: "a", etape: "accueil", montant: null, cree_le: instant(0) },
    { id: 2, visiteur: "a", etape: "prenom", montant: null, cree_le: instant(0) },
    { id: 3, visiteur: "b", etape: "accueil", montant: null, cree_le: instant(0) },
    { id: 4, visiteur: "a", etape: "achat", montant: PRIX, cree_le: instant(0) },
  ];

  const { contexte, page, erreurs } = await ouvrir(navigateur);
  let rendreFilm;
  const attente = new Promise((r) => (rendreFilm = r));
  await page.route("https://buffer-media-uploads.s3.amazonaws.com/**", async (r) => { await attente; await r.fulfill({ status: 200, contentType: "video/mp4", body: "" }); });
  await page.route("https://images.buffer.com/**", (r) => r.fulfill({ status: 200, contentType: "image/svg+xml", body: '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 9 16"/>' }));
  const lire = async (selecteur) => (await page.locator(selecteur).first().innerText()).replace(/\s+/g, " ").trim();
  const gros = async () => (await lire(".gros")).replace(/\s/g, "");
  const aller = async (ecran) => {
    await page.goto(`${SITE}/admin/tableau#${ecran}`);
    await page.locator(ecran === "accueil" ? ".cartes" : ecran === "videos" ? ".couvertures" : ecran === "calendrier" ? ".mois" : ".bascule").waitFor();
  };
  const relire = async () => {
    etat.tables.lectures.length = 0;
    await fetch(`${SITE}/api/releve`);
    await page.reload();
  };
  const choisir = (nom) => page.getByRole("button", { name: nom, exact: true }).click();
  const titres = () => page.locator(".couv p").allInnerTexts();
  const deborde = () => page.evaluate(() => document.documentElement.scrollWidth > innerWidth || document.querySelector(".gros")?.scrollWidth > innerWidth);
  const capture = (nom) => page.screenshot({ path: path.join(CAPTURES, `3-tableau${nom}.png`), fullPage: true });
  // Touche la barre d'il y a n jours, sur 30.
  const toucher = async (n) => {
    await page.locator(".graphe").scrollIntoViewIfNeeded();
    const b = await page.locator(".graphe").boundingBox();
    await page.mouse.move(b.x + ((29.5 - n) / 30) * b.width, b.y + 60);
    return lire(".lecture");
  };

  await page.goto(`${SITE}/admin/tableau`);
  await page.getByPlaceholder("Mot de passe").waitFor();
  assert.equal(await page.locator(".cartes").count(), 0, "le tableau s'ouvre sans mot de passe");
  await page.getByPlaceholder("Mot de passe").fill(MDP_ADMIN);
  await page.getByRole("button", { name: "Entrer" }).click();
  await page.locator(".cartes").waitFor();
  assert.ok(page.url().endsWith("/admin/tableau"));

  // Accueil : un seul total, une carte par projet, et leur somme tombe juste (le compte inconnu n'en fait pas partie).
  assert.equal(await gros(), "11999");
  assert.equal(await page.locator(".carte").count(), 4);
  assert.match(await lire(".carte[href='#astro']"), /Ton année 2027 12 K 3 vidéos TikTok 12 K/);
  assert.match(await lire(".carte[href='#brumeville']"), /Brumeville 249 1 vidéo TikTok 249/);
  assert.match(await lire(".argent"), /6,99 € 1 vente et 2 visiteurs sur Ton année 2027 .*Nouvelle vente, 6,99 €/);
  assert.match(await lire(".meilleure"), /11 K La vieille vidéo/);
  await choisir("7 jours");
  assert.equal(await gros(), "1250");
  await choisir("30 jours");
  assert.equal(await deborde(), false, "l'accueil déborde sur téléphone");
  await capture("");

  // Vidéos : tous les comptes, les plus vues d'abord.
  await page.getByRole("link", { name: "Vidéos", exact: true }).click();
  await page.locator(".couvertures").waitFor();
  assert.deepEqual(await titres(), ["La vieille vidéo", "La vidéo neuve", "La lanterne de Malo", "Pas à moi", "Sortie le même jour"], "titres nettoyés, les plus vues d'abord");
  // Couverture prise dans la vidéo, et celle de Buffer si le fichier n'est plus là.
  const neuve = page.locator(".couv", { hasText: "La vidéo neuve" });
  assert.equal(await neuve.locator("video").getAttribute("src"), `${film}#t=2`);
  rendreFilm();
  await neuve.locator(".image > img:not(.pastille)").waitFor();
  assert.equal(await deborde(), false, "la page Vidéos déborde sur téléphone");
  await capture("-videos");
  await choisir("Brumeville");
  assert.deepEqual(await titres(), ["La lanterne de Malo"], "le filtre laisse passer un autre projet");
  // Le bouton retour du téléphone ramène à l'accueil.
  await page.goBack();
  await page.locator(".cartes").waitFor();

  // Page d'un projet, ouverte depuis sa carte.
  await page.locator(".carte[href='#astro']").click();
  await page.locator(".graphe").waitFor();
  assert.equal(await gros(), "11750");
  assert.match(await lire(".etapes"), /Visiteurs 2 Ventes 1 .*6,99 €/);
  assert.equal(await page.locator(".avenir .t").count(), 1, "la vidéo programmée manque");
  assert.match(await toucher(2), /: 1 250 vues, 2 vidéos$/);
  assert.match(await toucher(10), /: 0 vue, 0 vidéo$/);
  const trace = await page.locator(".graphe").boundingBox();
  assert.ok(trace.width > 300 && trace.height > 100, "le graphique est écrasé");
  // Vues gagnées : 1 000 pour la neuve aujourd'hui, et la moitié des 500 de la vieille (deux jours d'écart).
  await choisir("Gagnées");
  assert.match(await toucher(0), /: 1 250 vues$/);
  assert.match(await toucher(1), /: 450 vues$/);
  assert.match(await toucher(9), /: 0 vue$/); // le cumul de départ de la vieille ne compte pas
  await choisir("90 jours");
  await choisir("Jour de sortie");
  await page.getByRole("heading", { name: "Vues par semaine de sortie" }).waitFor();
  assert.equal(await page.locator(".graphe > i").count(), 13);

  // Moins d'une semaine de relevés : on ne propose pas les vues gagnées, elles seraient fausses.
  const vieuxReleve = etat.tables.releves.shift();
  await page.reload();
  await page.getByRole("heading", { name: "Vues par jour de sortie" }).waitFor();
  assert.equal(await page.getByRole("button", { name: "Gagnées" }).count(), 0);
  assert.equal(await gros(), "11750");
  etat.tables.releves.unshift(vieuxReleve);

  // Calendrier : ce qui est sorti et ce qui est programmé, jour par jour.
  await aller("calendrier");
  const ouvrirJour = async (n) => {
    const d = new Date(`${jour(n)}T12:00:00Z`);
    const mois = d.toLocaleDateString("fr-FR", { month: "short" });
    await choisir(mois[0].toUpperCase() + mois.slice(1));
    const c = page.locator(".mois button").nth(d.getUTCDate() - 1);
    await c.click();
    return c;
  };
  assert.match(await (await ouvrirJour(-2)).getAttribute("aria-label"), /2 vidéos, 1\s250 vues$/);
  assert.match(await lire(".du-jour"), /La vidéo neuve/);
  assert.match(await lire(".du-jour"), /Sortie le même jour/);
  assert.equal(await deborde(), false, "le calendrier déborde sur téléphone");
  await capture("-calendrier");
  assert.match(await (await ouvrirJour(1)).getAttribute("class"), /prevu/, "la vidéo programmée manque au calendrier");
  assert.equal(await page.locator(".du-jour .ligne").count(), 1);

  // Un bouton par réseau dans le projet, avec seulement ses chiffres. L'ensemble compte une vidéo une seule fois.
  etat.buffer.canaux.push({ id: "i1", name: "ton.annee.2027" }, { id: "f1", name: "Ton année 2027" });
  etat.buffer.posts.push(
    post("insta", "Sur trois réseaux", 300, -0.01, "i1", "instagram"),
    { ...post("face", "Sur trois réseaux", 0, -0.01, "f1", "facebook"), metrics: [{ type: "impressions", value: 40 }] },
    post("tik", "Sur trois réseaux", 60, -0.01),
    post("insta2", "Bientôt sur Instagram", 0, 1, "i1", "instagram"),
  );
  await relire();
  await aller("astro");
  const reseau = (nom) => page.locator(".onglets").getByRole("button", { name: nom }).click();
  assert.deepEqual(await page.locator(".onglets button span").allInnerTexts(), ["Tous les réseaux", "TikTok", "Instagram", "Facebook"]);
  const commune = page.locator(".couv", { hasText: "Sur trois réseaux" });
  assert.equal(await commune.count(), 1, "la même vidéo apparaît plusieurs fois dans l'ensemble");
  const detail = (await commune.innerText()).replace(/\s+/g, " ");
  assert.match(detail, /^400 /);
  for (const n of ["TikTok 60", "Instagram 300", "Facebook 40"]) assert.ok(detail.includes(n), `il manque « ${n} » sous la vidéo`);
  assert.equal(await deborde(), false, "la page d'un projet déborde sur téléphone");
  await capture("-projet");
  await reseau("Instagram");
  assert.equal(await gros(), "300");
  assert.deepEqual(await titres(), ["Sur trois réseaux"], "le réseau choisi laisse passer un autre réseau");
  assert.deepEqual(await page.locator(".avenir .t").allInnerTexts(), ["Bientôt sur Instagram"], "les vidéos à venir montrent un autre réseau");
  assert.equal(await page.locator(".etapes").count(), 0, "les ventes n'ont pas de réseau");
  await reseau("Facebook");
  assert.equal(await gros(), "40");
  await page.getByRole("heading", { name: "Affichages par jour de sortie" }).waitFor();

  // Brumeville : ses vidéos viennent du deuxième compte Buffer, et seulement les siennes.
  await page.locator(".bascule").getByRole("link", { name: "Brumeville" }).click();
  await page.getByRole("heading", { name: "Brumeville", exact: true }).waitFor();
  assert.deepEqual(await titres(), ["La lanterne de Malo"], "un projet montre les vidéos d'un autre");
  assert.equal(await gros(), "249");

  // Son premier Short arrive de YouTube, par le même compte : un réseau de plus, et un lien vers YouTube.
  const short = "https://www.youtube.com/shorts/caillou";
  etat.buffer.brumeville.posts.push({ ...post("caillou", "Dans ma ville, quand tu dois un pardon à quelqu'un, un caillou pousse dans ta chaussure.", 31, -1, "b2", "youtube"), assets: [{ thumbnail: image("#543"), source: short }] });
  await relire();
  await reseau("YouTube");
  assert.deepEqual(await titres(), ["Le caillou"]);
  assert.equal(await page.locator("a.couv").getAttribute("href"), short);

  // NegoScore : la même vidéo a une légende par réseau, elle ne compte qu'une fois. La photo de profil Facebook n'est pas une vidéo.
  const filmNego = "https://buffer-media-uploads.s3.amazonaws.com/o/nego";
  const assets = [{ thumbnail: `https://images.buffer.com/thumbnail/x?url=${encodeURIComponent(filmNego)}`, source: filmNego }];
  etat.buffer.negoscore.canaux = [{ id: "n1", name: "negoscore" }, { id: "n2", name: "NegoScore" }];
  etat.buffer.negoscore.posts = [
    { ...post("nego-i", "La marque s'est trompée de conversation. #ugc", 55, -3, "n1", "instagram"), assets },
    { ...post("nego-f", "Vous auriez répondu quoi ?", 0, -3, "n2", "facebook"), assets, metrics: [{ type: "impressions", value: 20 }] },
    { ...post("nego-profil", "", 0, -1, "n2", "facebook"), assets: [{ thumbnail: image("#13f"), source: image("#13f") }], metrics: [{ type: "impressions", value: 1 }] },
  ];
  await relire();
  await aller("negoscore");
  assert.equal(await page.locator(".couv").count(), 1, "NegoScore : vidéo en double ou photo de profil comptée");
  assert.match(await lire(".couv"), /^75 .*Instagram 55 Facebook 20/);
  await page.getByText("Les visites et les ventes de negoscore.fr ne sont pas encore branchées").waitFor();
  // Un compte relié mais encore sans aucune publication.
  await aller("sniper");
  await page.getByText("Aucune vidéo sortie sur cette période").waitFor();
  assert.equal(await page.locator(".couv").count(), 0, "Sniper montre les vidéos d'un autre projet");

  // Sa première vidéo arrive avec sa propre clé.
  etat.buffer.sniper.canaux = [{ id: "s1", name: "sniper.cv" }, { id: "s2", name: "sniper.toncv" }, { id: "s3", name: "Sniper CV" }];
  etat.buffer.sniper.posts = [post("cv", "Ton CV passe-t-il les filtres ? #cv", 30, -1, "s1")];
  await relire();
  await page.locator(".couv").waitFor();
  assert.deepEqual(await titres(), ["Ton CV passe-t-il les filtres ?"]);

  // Sur ordinateur aussi.
  await page.setViewportSize({ width: 1280, height: 860 });
  for (const ecran of ["accueil", "astro", "videos", "calendrier"]) {
    await aller(ecran);
    assert.equal(await deborde(), false, `${ecran} déborde sur ordinateur`);
    await capture(`-ordi-${ecran}`);
  }

  // Pas plus d'une lecture toutes les 3 heures, même si on insiste.
  const appels = etat.buffer.appels;
  assert.equal((await fetch(`${SITE}/api/releve`)).status, 200);
  assert.equal(etat.buffer.appels, appels, "Buffer est relu trop souvent");

  // Une panne de Buffer se voit, sans perdre les chiffres d'avant. Elle ne touche ici que le compte principal :
  // la vidéo sortie entre-temps sur l'autre compte doit quand même arriver.
  etat.buffer.brumeville.posts.push(post("rose", "Dans ma ville, quand tu es amoureux, ta lanterne devient rose. #histoire", 12, -0.5, "b1"));
  etat.buffer.panne = true;
  await relire();
  await page.getByText("La dernière lecture de Buffer a échoué").waitFor();
  await aller("videos");
  assert.equal(await page.locator(".couv").count(), 10);
  assert.ok((await titres()).includes("La lanterne rose"), "la panne d'un compte fait perdre le relevé de l'autre");
  assert.deepEqual(erreurs, [], "erreurs dans le navigateur");
  await contexte.close();
}

await principal().catch((e) => {
  console.log(`✗ ${e.message}`);
  process.exitCode = 1;
});
