// Chargé dans le serveur du site pendant la vérification (node --import).
// Stripe est redirigé vers les faux services locaux, et toute autre sortie vers internet est refusée :
// même avec un .env.local rempli, la vérification ne peut ni débiter, ni écrire en base, ni envoyer d'email.
import http from "node:http";
import https from "node:https";
import { syncBuiltinESMExports } from "node:module";

const FAUX = new URL(process.env.FAUX_SERVICES_URL);
const LOCAL = new Set(["localhost", "127.0.0.1", "[::1]"]);

https.request = (options, retour) => {
  const hote = options?.host ?? options?.hostname;
  if (hote !== "api.stripe.com") throw new Error(`Vérification : sortie réseau bloquée vers ${hote ?? options}`);
  const { method, path, headers } = options;
  const req = http.request({ host: FAUX.hostname, port: FAUX.port, method, path, headers }, retour);
  // Le SDK Stripe attend « secureConnect » avant d'envoyer le corps ; en http, l'événement est « connect ».
  req.on("socket", (s) => {
    if (s.connecting) s.once("connect", () => s.emit("secureConnect"));
  });
  return req;
};
https.get = () => {
  throw new Error("Vérification : sortie réseau bloquée (https.get)");
};
syncBuiltinESMExports();

const vraiFetch = globalThis.fetch;
globalThis.fetch = (entree, init) => {
  const url = new URL(typeof entree === "string" || entree instanceof URL ? entree : entree.url);
  if (!LOCAL.has(url.hostname)) return Promise.reject(new Error(`Vérification : sortie réseau bloquée vers ${url.hostname}`));
  return vraiFetch(entree, init);
};
