// Les lieux de Brumeville, construits en 3D dans une seule scène.
// rue : le long de -z (de z=8 à z=-58), gare au bout (z≈-86), cour en x=-300, chambre en x=300.
import * as THREE from 'three';

const TL = new THREE.TextureLoader();
const cache = {};
function tex(nom, rep, couleur = true) {
  const k = nom + (rep ? rep.join('x') : '');
  if (cache[k]) return cache[k];
  const ext = (nom === 'arbre' || nom === 'buisson') ? '.png' : '.jpg';
  const t = TL.load(new URL('./tex/' + nom + ext, import.meta.url).href);
  if (couleur) t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8;
  if (rep) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep[0], rep[1]); }
  return (cache[k] = t);
}
const std = (o) => new THREE.MeshStandardMaterial({ roughness: 0.95, ...o });
const coul = (c, r = 0.95) => std({ color: c, roughness: r });
// façade : version de nuit (fenêtres allumées) + masque des lumières, échangés par le studio en ambiance nuit
const FAC = {};
function facade(nom) {
  if (FAC[nom]) return FAC[nom];
  const m = std({ map: tex(nom) });
  m.userData.nuit = { jour: m.map, map: tex(nom + '_nuit'), lum: tex(nom + '_lum') };
  return (FAC[nom] = m);
}

function boite(S, l, h, p, mat, x, y, z, ombre = true) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(l, h, p), mat);
  m.position.set(x, y, z); m.castShadow = ombre; m.receiveShadow = true; S.add(m); return m;
}
function sol(S, l, p, mat, x, z, y = 0) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(l, p), mat);
  m.rotation.x = -Math.PI / 2; m.position.set(x, y, z); m.receiveShadow = true; S.add(m); return m;
}
// arbre / buisson : deux plans croisés découpés
function decoupe(S, nom, x, z, h, ratio) {
  const t = tex(nom);
  const mat = std({ map: t, alphaTest: 0.5, side: THREE.DoubleSide, roughness: 1 });
  const dep = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: t, alphaTest: 0.5 });
  const g = new THREE.Group();
  for (const a of [0, Math.PI / 2]) {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(h * ratio, h), mat);
    m.position.y = h / 2; m.rotation.y = a + 0.4; m.castShadow = true; m.customDepthMaterial = dep; g.add(m);
  }
  g.position.set(x, 0, z); S.add(g); return g;
}
function maison(S, fac, cote, z, larg = 4.2, haut = 6.3, prof = 7) {
  const mur = coul(0xcfc6b8);
  const face = facade(fac);
  // face tournée vers la rue (côté -cote en x)
  const mats = cote < 0 ? [face, mur, mur, mur, mur, mur] : [mur, face, mur, mur, mur, mur];
  const x = cote * (5.4 + prof / 2);
  boite(S, prof, haut, larg, mats, x, haut / 2, z);
  // toit à deux pans (prisme)
  const toit = std({ map: tex('toit', [3, 2]) });
  const geo = new THREE.CylinderGeometry(0.01, prof * 0.62, 2.2, 4, 1, false, Math.PI / 4);
  const t = new THREE.Mesh(geo, toit); t.scale.set(1, 1, larg / (prof * 0.88)); t.position.set(x, haut + 1.1, z);
  t.castShadow = true; S.add(t);
  // cheminée
  boite(S, 0.6, 1.4, 0.6, coul(0x8a6d5c), x + cote * 1.2, haut + 1.6, z + 0.9);
}
let HALO = null;
function lampadaire(S, x, z, lumiere) {
  boite(S, 0.12, 3.6, 0.12, coul(0x23262a, 0.5), x, 1.8, z);
  boite(S, 0.5, 0.1, 0.12, coul(0x23262a, 0.5), x - Math.sign(x) * 0.25, 3.6, z);
  const b = new THREE.Mesh(new THREE.SphereGeometry(0.2, 16, 12), new THREE.MeshBasicMaterial({ color: 0xfff1cf, fog: false }));
  b.position.set(x - Math.sign(x) * 0.45, 3.45, z); S.add(b);
  const l = new THREE.PointLight(0xffc98a, lumiere ? 4 : 0, 9, 1.6); l.position.copy(b.position); S.add(l);
  // cône de lumière visible (allumé seulement la nuit)
  const cg = new THREE.ConeGeometry(2.0, 3.4, 24, 1, true); cg.translate(0, -1.7, 0);
  const cone = new THREE.Mesh(cg, new THREE.MeshBasicMaterial({ color: 0xbfd0ff, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, fog: false }));
  cone.position.copy(b.position); cone.visible = false; S.add(cone);
  // halo lumineux autour de l'ampoule (visible la nuit, la brume « s'allume »)
  if (!HALO) { const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'); const r = g.createRadialGradient(64, 64, 0, 64, 64, 64);
    r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(0.15, 'rgba(255,255,255,.55)'); r.addColorStop(0.45, 'rgba(255,255,255,.14)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, 128, 128); HALO = new THREE.CanvasTexture(c); }
  const halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: HALO, color: 0xb8c8ff, transparent: true, opacity: 0.7, blending: THREE.AdditiveBlending, depthWrite: false, fog: false }));
  halo.scale.setScalar(3.2); halo.position.copy(b.position); halo.visible = false; S.add(halo);
  (S.userData.lampes = S.userData.lampes || []).push({ l, cone, jour: lumiere ? 4 : 0, b, halo });
}
function banc(S, x, z, rot = 0) {
  const g = new THREE.Group(); const bois = coul(0x7a5236), fer = coul(0x2b2b2b, 0.5);
  const add = (l, h, p, m, px, py, pz) => { const b = new THREE.Mesh(new THREE.BoxGeometry(l, h, p), m); b.position.set(px, py, pz); b.castShadow = b.receiveShadow = true; g.add(b); };
  add(1.8, 0.08, 0.5, bois, 0, 0.5, 0); add(1.8, 0.4, 0.06, bois, 0, 0.8, -0.24);
  for (const s of [-0.8, 0.8]) add(0.06, 0.5, 0.45, fer, s, 0.25, 0);
  g.position.set(x, 0, z); g.rotation.y = rot; S.add(g);
}

export function construire(S) {
  // ---------- RUE ----------
  sol(S, 7.4, 140, std({ map: tex('paves', [2.5, 46]) }), 0, -40);
  for (const c of [-1, 1]) {
    const t = boite(S, 1.8, 0.16, 140, std({ map: tex('trottoir', [1, 55]) }), c * 4.5, 0.08, -40, false);
    t.castShadow = false;
    boite(S, 0.18, 0.18, 140, coul(0x9b968e), c * 3.65, 0.09, -40, false);
  }
  const facs = ['fac_a', 'fac_b', 'fac_c', 'fac_d', 'fac_e', 'fac_f'];
  for (const c of [-1, 1]) for (let i = 0; i < 12; i++) {
    if (c > 0 && i === 5) continue; // rue transversale = « le coin de la rue »
    const f = (c < 0 && i === 1) ? 'fac_a' : facs[(i * 2 + (c > 0 ? 3 : 0) + (i % 3)) % 6];
    const haut = ['fac_c', 'fac_f'].includes(f) ? 10.2 : 9.3;
    maison(S, f, c, 8 - i * 6.2, 6.22, haut, 9);
  }
  // rue transversale à droite (z = -23)
  sol(S, 24, 6.2, std({ map: tex('paves', [7, 2]) }), 18, -23, 0.005);
  // arbres, buissons, lampadaires, bancs
  for (let i = 0; i < 8; i++) { const c = i % 2 ? 1 : -1, z = 4 - i * 8.3; if (c > 0 && z < -18 && z > -28) continue; decoupe(S, 'arbre', c * 4.5, z, 6.5, 2 / 3); }
  for (let i = 0; i < 6; i++) { const c = i % 2 ? -1 : 1; decoupe(S, 'buisson', c * 5.05, -6 - i * 9.5, 1.3, 1); }
  [[ -3.95, 6, 1], [3.95, -4, 1], [-3.95, -16, 0], [3.95, -30, 1], [-3.95, -44, 0], [3.95, -56, 1]].forEach(([x, z, l]) => lampadaire(S, x, z, l));
  // lampe de porche de la maison de Lou (façade gauche, porte en z = 1.8)
  { const l = new THREE.PointLight(0xffc98a, 9, 9, 1.4); l.position.set(-4.9, 2.9, 3.0); S.add(l); boite(S, 0.12, 0.22, 0.12, std({ color: 0xffe2b0, emissive: 0xffc27a, emissiveIntensity: 1.5 }), -5.3, 2.9, 3.0, false); }
  banc(S, -4.6, -10, Math.PI / 2); banc(S, 4.6, -38, -Math.PI / 2);

  // ---------- GARE (place au bout de la rue) ----------
  sol(S, 34, 34, std({ map: tex('paves', [11, 11]) }), 0, -76, 0.003);
  const gare = facade('gare'), murG = coul(0xd8cdb8);
  boite(S, 22, 14.6, 9, [murG, murG, coul(0x5b5552), murG, gare, murG], 0, 7.3, -91);
  for (const c of [-1, 1]) { maison(S, 'fac_d', c * 1.9, -65, 6.22, 9.3, 9); maison(S, 'fac_e', c * 1.9, -58.8, 6.22, 9.3, 9); }
  banc(S, -7, -80, 0); banc(S, 7, -80, 0); lampadaire(S, -9.5, -76, 1); lampadaire(S, 9.5, -76, 0);
  [[1.9, -59.5], [3.2, -64], [-3.2, -69], [3.2, -74], [-3.2, -79]].forEach(([x, z]) => lampadaire(S, x, z, 0)); // allée de lumières vers la gare
  decoupe(S, 'arbre', -12, -84, 7, 2 / 3); decoupe(S, 'arbre', 12, -84, 7, 2 / 3);

  // ---------- COUR D'ÉCOLE (x = -300) ----------
  const CX = -300;
  sol(S, 40, 40, std({ map: tex('cour', [3, 3]) }), CX, 0);
  const ecole = std({ map: tex('ecole') }), murE = coul(0xb9654f);
  boite(S, 18, 12, 8, [murE, murE, coul(0x5b5552), murE, ecole, murE], CX, 6, -14);
  for (const c of [-1, 1]) boite(S, 0.5, 2.6, 30, std({ map: tex('mur', [6, 1]) }), CX + c * 13, 1.3, -2);
  decoupe(S, 'arbre', CX - 8, -6, 7, 2 / 3); decoupe(S, 'arbre', CX + 9, -8, 7.5, 2 / 3);
  banc(S, CX - 10, 2, Math.PI / 2); decoupe(S, 'buisson', CX + 11.5, 3, 1.4, 1);

  // ---------- CHAMBRE (x = 300) ----------
  const RX = 300, L = 5.2, P = 5.2, H = 2.9;
  sol(S, L, P, std({ map: tex('parquet', [2, 2]) }), RX, 0);
  const pap = std({ map: tex('papier', [2.5, 1.5]) });
  const murF = new THREE.Mesh(new THREE.PlaneGeometry(L, H), pap); murF.position.set(RX, H / 2, -P / 2); murF.receiveShadow = true; S.add(murF);
  const murGc = new THREE.Mesh(new THREE.PlaneGeometry(P, H), pap); murGc.rotation.y = Math.PI / 2; murGc.position.set(RX - L / 2, H / 2, 0); murGc.receiveShadow = true; S.add(murGc);
  const murD = new THREE.Mesh(new THREE.PlaneGeometry(P, H), pap); murD.rotation.y = -Math.PI / 2; murD.position.set(RX + L / 2, H / 2, 0); murD.receiveShadow = true; S.add(murD);
  const plaf = new THREE.Mesh(new THREE.PlaneGeometry(L, P), coul(0xf2efe8)); plaf.rotation.x = Math.PI / 2; plaf.position.set(RX, H, 0); S.add(plaf);
  // fenêtre (on voit la brume dehors)
  const vitre = new THREE.Mesh(new THREE.PlaneGeometry(1.5, 1.5), new THREE.MeshBasicMaterial({ color: 0xd4d6d6, fog: false }));
  vitre.position.set(RX + 0.6, 1.75, -P / 2 + 0.01); S.add(vitre);
  const bl = coul(0xf4f1ea);
  boite(S, 1.7, 0.1, 0.12, bl, RX + 0.6, 2.53, -P / 2 + 0.05, false); boite(S, 1.7, 0.14, 0.3, bl, RX + 0.6, 0.97, -P / 2 + 0.12, false);
  boite(S, 0.1, 1.6, 0.12, bl, RX - 0.18, 1.75, -P / 2 + 0.05, false); boite(S, 0.1, 1.6, 0.12, bl, RX + 1.38, 1.75, -P / 2 + 0.05, false);
  boite(S, 0.06, 1.5, 0.06, bl, RX + 0.6, 1.75, -P / 2 + 0.05, false); boite(S, 1.5, 0.06, 0.06, bl, RX + 0.6, 1.75, -P / 2 + 0.05, false);
  // rideaux
  for (const c of [-1, 1]) boite(S, 0.35, 1.9, 0.08, coul(0xe8b04a), RX + 0.6 + c * 0.95, 1.7, -P / 2 + 0.15);
  // lit
  boite(S, 1.2, 0.35, 2.2, coul(0x8a5a3a), RX - 1.85, 0.25, 0.6);
  boite(S, 1.1, 0.2, 2.1, coul(0xf2f2f2), RX - 1.85, 0.52, 0.6);
  boite(S, 1.14, 0.12, 1.5, coul(0x3b7fb6), RX - 1.85, 0.65, 0.95);
  boite(S, 0.8, 0.16, 0.45, coul(0xffffff), RX - 1.85, 0.7, -0.25);
  boite(S, 1.2, 1.0, 0.1, coul(0x8a5a3a), RX - 1.85, 0.6, -0.5);
  // bureau + lampe
  boite(S, 1.3, 0.07, 0.65, coul(0xb07a4a), RX + 1.9, 0.78, 0.3);
  for (const [dx, dz] of [[-0.6, -0.28], [0.6, -0.28], [-0.6, 0.28], [0.6, 0.28]]) boite(S, 0.06, 0.78, 0.06, coul(0x8a5a3a), RX + 1.9 + dx, 0.39, 0.3 + dz);
  boite(S, 0.05, 0.4, 0.05, coul(0x333333), RX + 2.2, 1.0, 0.1);
  const abat = new THREE.Mesh(new THREE.ConeGeometry(0.2, 0.22, 20, 1, true), std({ color: 0xf2c94c, side: THREE.DoubleSide, emissive: 0x7a5a10 }));
  abat.position.set(RX + 2.2, 1.25, 0.1); S.add(abat);
  const lampe = new THREE.PointLight(0xffc27a, 5, 6, 1.5); lampe.position.set(RX + 2.2, 1.2, 0.2); S.add(lampe);
  // tapis, étagère, posters
  const tapis = new THREE.Mesh(new THREE.CircleGeometry(1, 40), coul(0xd9725b)); tapis.rotation.x = -Math.PI / 2; tapis.position.set(RX, 0.01, 0.8); tapis.receiveShadow = true; S.add(tapis);
  boite(S, 1.0, 0.05, 0.25, coul(0x8a5a3a), RX - 1.0, 2.0, -P / 2 + 0.13);
  [0xc0392b, 0x2e86c1, 0x27ae60, 0xf1c40f, 0x8e44ad].forEach((c, i) => boite(S, 0.09, 0.32 - (i % 2) * 0.05, 0.2, coul(c), RX - 1.38 + i * 0.12, 2.18, -P / 2 + 0.14));
  const poster = new THREE.Mesh(new THREE.PlaneGeometry(0.7, 0.95), coul(0x355c7d)); poster.rotation.y = Math.PI / 2; poster.position.set(RX - L / 2 + 0.01, 1.9, 1.3); S.add(poster);
  const fus = new THREE.Mesh(new THREE.CircleGeometry(0.2, 24), coul(0xf8b195)); fus.rotation.y = Math.PI / 2; fus.position.set(RX - L / 2 + 0.02, 2.0, 1.3); S.add(fus);
}

export const LIEUX = { rue: [0, -20], gare: [0, -75], cour: [-300, 0], chambre: [300, 0] };
