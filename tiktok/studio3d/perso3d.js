// Persos 3D en blocs (low-poly, facettes) avec visage dessiné, façon comptes « histoires 3D ».
// Squelette = hiérarchie de groupes ; chaque os pointe vers -Y. Bras et jambes posés par cinématique inverse
// à 2 segments (mains qui attrapent, pieds collés au sol pendant la marche).
import * as THREE from 'three';

const DIM = {
  enfant: { hanche: 0.6, cuisse: 0.29, tibia: 0.27, buste: 0.4, epL: 0.15, hanL: 0.075, tete: 0.135, cou: 0.07,
    bras: 0.22, avbras: 0.2, main: 0.055, rB: 0.16, rH: 0.165, rM: 0.045, rJ: 0.05, jupe: 0.12, foulee: 0.62, lev: 0.09 },
  adulte: { hanche: 0.9, cuisse: 0.43, tibia: 0.41, buste: 0.58, epL: 0.19, hanL: 0.1, tete: 0.12, cou: 0.09,
    bras: 0.31, avbras: 0.28, main: 0.065, rB: 0.19, rH: 0.2, rM: 0.05, rJ: 0.062, jupe: 0.3, foulee: 1.0, lev: 0.12 },
};
const CHEV = 0.07; // hauteur de cheville pied posé
const mat = (c, o = {}) => new THREE.MeshStandardMaterial(Object.assign({ color: c, flatShading: true, roughness: 0.85 }, o));
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const easeIO = (x) => (x < 0.5 ? 2 * x * x : 1 - Math.pow(-2 * x + 2, 2) / 2);

function cyl(rt, rb, h, c, seg = 7) {
  const g = new THREE.CylinderGeometry(rt, rb, h, seg); g.translate(0, -h / 2, 0);
  const m = new THREE.Mesh(g, mat(c)); m.castShadow = true; return m;
}
function boule(r, c, ws = 9, hs = 7) { const m = new THREE.Mesh(new THREE.SphereGeometry(r, ws, hs), mat(c)); m.castShadow = true; return m; }

export function creerPerso(def0, S) {
  const D = DIM[def0.taille];
  // peau pâle et désaturée façon Minuit (la teinte du perso reste perceptible)
  const pc = new THREE.Color(def0.peau), gris = new THREE.Color('#bdb6ae'), sat = (c, k) => { const o = new THREE.Color(c), g = (o.r + o.g + o.b) / 3; return '#' + o.lerp(new THREE.Color(g, g, g), k).getHexString(); };
  const def = Object.assign({}, def0, { peau: '#' + pc.lerp(gris, 0.7).getHexString(), manteau: sat(def0.manteau, 0.35), pantalon: sat(def0.pantalon, 0.3), echarpe: def0.echarpe && sat(def0.echarpe, 0.25) });
  const root = new THREE.Group(); S.add(root);
  const os = {};
  // bassin
  const bassin = new THREE.Group(); root.add(bassin); os.bassin = bassin;
  // buste (pivot à la hanche, monte vers +Y)
  const buste = new THREE.Group(); bassin.add(buste); os.buste = buste;
  const torse = new THREE.Mesh(new THREE.CylinderGeometry(D.rH * 0.92, D.rB, D.buste, 8), mat(def.manteau));
  torse.position.y = D.buste / 2; torse.scale.z = 0.72; torse.castShadow = true; buste.add(torse);
  // bas du manteau (jupe), sur le bassin
  const jupe = new THREE.Mesh(new THREE.CylinderGeometry(D.rB * 1.0, D.rB * (def.taille === 'adulte' ? 1.28 : 1.1), D.jupe, 8, 1, true), mat(def.manteau, { side: THREE.DoubleSide }));
  jupe.position.y = -D.jupe / 2 + 0.02; jupe.scale.z = 0.74; jupe.castShadow = true; bassin.add(jupe);
  // boutons
  for (let i = 0; i < 3; i++) { const b = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.016, 0.02), mat(def.taille === 'enfant' ? '#7a4b2a' : '#2a2a2a')); b.position.set(0, D.buste * (0.25 + i * 0.22), D.rB * 0.72); buste.add(b); }
  // col / écharpe
  if (def.echarpe) {
    const t = new THREE.Mesh(new THREE.TorusGeometry(D.rH * 0.62, 0.045, 6, 10), mat(def.echarpe)); t.rotation.x = Math.PI / 2; t.position.y = D.buste + 0.01; t.scale.y = 0.8; buste.add(t);
    const pan = new THREE.Mesh(new THREE.BoxGeometry(0.07, 0.24, 0.025), mat(def.echarpe)); pan.position.set(0.05, D.buste - 0.13, D.rH * 0.7); pan.rotation.x = -0.12; buste.add(pan);
  } else {
    const col = new THREE.Mesh(new THREE.CylinderGeometry(D.rH * 0.5, D.rH * 0.62, 0.06, 8), mat(def.col || def.manteau)); col.position.y = D.buste + 0.01; buste.add(col);
  }
  // tête
  const cou = new THREE.Group(); cou.position.y = D.buste; buste.add(cou); os.cou = cou;
  const tete = new THREE.Group(); tete.position.y = D.cou + D.tete * 1.15; cou.add(tete); os.tete = tete;
  const nuq = cyl(D.tete * 0.38, D.tete * 0.42, D.cou + D.tete * 0.6, def.peau, 7); nuq.position.y = D.cou + D.tete * 0.2; cou.add(nuq);
  const OV = [1, 1.28, 1.02]; // tête en œuf
  const crane = new THREE.Mesh(new THREE.SphereGeometry(D.tete, 16, 12), mat(def.peau, { flatShading: false })); crane.scale.set(...OV); crane.castShadow = true; tete.add(crane);
  // visage dessiné (texture redessinée quand l'expression change)
  const cv = document.createElement('canvas'); cv.width = cv.height = 256;
  const ftex = new THREE.CanvasTexture(cv); ftex.colorSpace = THREE.SRGBColorSpace;
  const fg = new THREE.SphereGeometry(D.tete * 1.015, 24, 18, Math.PI / 2 - 0.95, 1.9, Math.PI / 2 - 0.95, 1.9);
  const face = new THREE.Mesh(fg, new THREE.MeshStandardMaterial({ map: ftex, transparent: true, alphaTest: 0.05, roughness: 0.9, polygonOffset: true, polygonOffsetFactor: -2 }));
  face.scale.set(...OV); tete.add(face);
  // cheveux
  const ch = mat(def.cheveux);
  // cheveux : casque lisse (haut du crâne) + arrière, alignés sur le crâne pour ne pas laisser dépasser la peau
  const casque = new THREE.Mesh(new THREE.SphereGeometry(D.tete * 1.05, 16, 12, 0, Math.PI * 2, 0, Math.PI * 0.4), mat(def.cheveux, { flatShading: false, side: THREE.DoubleSide }));
  casque.scale.set(...OV); casque.castShadow = true; tete.add(casque);
  const arriere = new THREE.Mesh(new THREE.SphereGeometry(D.tete * 1.05, 16, 12, Math.PI * 1.05, Math.PI * 0.9, Math.PI * 0.38, Math.PI * (def.coiffure === 'carre' ? 0.42 : 0.3)), mat(def.cheveux, { flatShading: false, side: THREE.DoubleSide }));
  arriere.scale.set(...OV); tete.add(arriere);
  if (def.coiffure === 'garcon') {
    for (const [x, z, a, r] of [[-0.35, 0.45, -0.4, 0.34], [0.0, 0.55, 0.05, 0.38], [0.35, 0.42, 0.45, 0.32], [0.1, 0.1, 0.2, 0.36], [-0.25, 0.05, -0.3, 0.3]]) {
      const m = new THREE.Mesh(new THREE.SphereGeometry(D.tete * r, 7, 5), mat(def.cheveux)); m.scale.set(1, 0.45, 1);
      m.position.set(x * D.tete, D.tete * 1.2, z * D.tete); m.rotation.set(0.35, 0, -a); tete.add(m);
    }
    const frange = new THREE.Mesh(new THREE.SphereGeometry(D.tete * 0.62, 9, 6, 0, Math.PI * 2, 0, Math.PI * 0.5), mat(def.cheveux));
    frange.scale.set(1.25, 0.42, 0.9); frange.position.set(-D.tete * 0.12, D.tete * 0.82, D.tete * 0.5); frange.rotation.set(0.55, 0, 0.15); tete.add(frange);
  } else if (def.coiffure === 'chignon') {
    const b = new THREE.Mesh(new THREE.SphereGeometry(D.tete * 0.42, 8, 6), ch); b.position.set(0, D.tete * 1.25, -D.tete * 0.4); b.castShadow = true; tete.add(b);
  } else if (def.coiffure === 'boucles') {
    for (const c of [-1, 1]) { const b = new THREE.Mesh(new THREE.SphereGeometry(D.tete * 0.45, 7, 5), ch); b.position.set(c * D.tete * 0.85, D.tete * 0.45, -D.tete * 0.2); tete.add(b); }
  } else if (def.coiffure === 'carre') {
    const b = new THREE.Mesh(new THREE.CylinderGeometry(D.tete * 1.08, D.tete * 1.15, D.tete * 1.1, 10, 1, true, Math.PI * 0.75, Math.PI * 1.5), mat(def.cheveux, { side: THREE.DoubleSide }));
    b.position.set(0, D.tete * 0.05, -D.tete * 0.05); tete.add(b);
  }
  if (def.barbe) { const b = new THREE.Mesh(new THREE.SphereGeometry(D.tete * 0.98, 10, 6, Math.PI * 0.2, Math.PI * 0.6, Math.PI * 0.6, Math.PI * 0.3), ch); b.rotation.y = 0; tete.add(b); }
  // bras
  const bras = {};
  for (const c of [-1, 1]) {
    const k = c < 0 ? 'g' : 'd';
    const ep = new THREE.Group(); ep.position.set(c * D.epL, D.buste - 0.05, 0); buste.add(ep);
    const epaule = boule(D.rM * 1.25, def.manteau, 7, 5); ep.add(epaule);
    const haut = cyl(D.rM * 1.05, D.rM * 0.95, D.bras, def.manteau); ep.add(haut);
    const coude = new THREE.Group(); coude.position.y = -D.bras; ep.add(coude);
    coude.add(boule(D.rM * 0.95, def.manteau, 6, 5));
    const av = cyl(D.rM * 0.95, D.rM * 0.88, D.avbras, def.manteau); coude.add(av);
    const poignet = new THREE.Group(); poignet.position.y = -D.avbras; coude.add(poignet);
    const main = boule(D.main, def.peau, 7, 5); main.scale.set(0.95, 1.15, 0.75); main.position.y = -D.main * 0.7; poignet.add(main);
    const pouce = boule(D.main * 0.42, def.peau, 5, 4); pouce.position.set(-c * D.main * 0.75, -D.main * 0.4, D.main * 0.3); poignet.add(pouce);
    bras[k] = { ep, coude, poignet };
  }
  // jambes
  const jambes = {};
  for (const c of [-1, 1]) {
    const k = c < 0 ? 'g' : 'd';
    const h = new THREE.Group(); h.position.set(c * D.hanL, 0, 0); bassin.add(h);
    h.add(cyl(D.rJ * 1.1, D.rJ, D.cuisse, def.pantalon));
    const genou = new THREE.Group(); genou.position.y = -D.cuisse; h.add(genou);
    genou.add(boule(D.rJ * 0.95, def.pantalon, 6, 5));
    genou.add(cyl(D.rJ, D.rJ * 0.9, D.tibia, def.pantalon));
    const cheville = new THREE.Group(); cheville.position.y = -D.tibia; genou.add(cheville);
    const botte = new THREE.Mesh(new THREE.BoxGeometry(D.rJ * 2.3, 0.1, D.rJ * 4.2), mat(def.bottes)); botte.position.set(0, -0.025, D.rJ * 0.9); botte.castShadow = true;
    const tige = new THREE.Mesh(new THREE.CylinderGeometry(D.rJ * 1.15, D.rJ * 1.15, 0.12, 7), mat(def.bottes)); tige.position.y = 0.03; tige.castShadow = true;
    const pied = new THREE.Group(); pied.add(botte); pied.add(tige); cheville.add(pied);
    jambes[k] = { h, genou, cheville, pied };
  }
  // ancres (points où d'autres persos peuvent poser les mains)
  const ancre = (parent, x, y, z) => { const o = new THREE.Object3D(); o.position.set(x, y, z); parent.add(o); return o; };
  const A = {
    dos: ancre(buste, 0, D.buste * 0.6, -D.rB * 0.78), dos_g: ancre(buste, -D.rB * 0.5, D.buste * 0.55, -D.rB * 0.72), dos_d: ancre(buste, D.rB * 0.5, D.buste * 0.55, -D.rB * 0.72),
    ventre: ancre(buste, 0, D.buste * 0.4, D.rB * 0.8), epaule_g: ancre(bras.g.ep, 0, D.rM, 0), epaule_d: ancre(bras.d.ep, 0, D.rM, 0),
    tete: ancre(tete, 0, D.tete * 0.6, -D.tete * 0.3), joue_g: ancre(tete, -D.tete * 0.9, -D.tete * 0.2, D.tete * 0.3), joue_d: ancre(tete, D.tete * 0.9, -D.tete * 0.2, D.tete * 0.3),
    main_g: ancre(bras.g.poignet, 0, -D.main * 0.7, 0), main_d: ancre(bras.d.poignet, 0, -D.main * 0.7, 0),
    taille_g: ancre(bassin, -D.rB * 0.95, 0.05, 0), taille_d: ancre(bassin, D.rB * 0.95, 0.05, 0),
  };
  const P = { def, D, root, os, bras, jambes, ancres: A, ftex, cv, faceKey: '' };
  return P;
}

// oriente un os (qui pointe vers -Y) vers un point du monde
const _q = new THREE.Quaternion(), _v = new THREE.Vector3(), _w = new THREE.Vector3(), _m = new THREE.Matrix4();
function viser(o, cible) {
  o.parent.updateMatrixWorld(true);
  _m.copy(o.parent.matrixWorld).invert();
  _v.copy(cible).applyMatrix4(_m).sub(o.position).normalize();
  o.quaternion.setFromUnitVectors(V(0, -1, 0), _v);
}
// IK 2 segments en 3D : racine (os), milieu (os enfant), cible monde, pôle monde (direction de pliage)
function ik(o1, o2, l1, l2, cible, pole) {
  o1.parent.updateMatrixWorld(true);
  const S = new THREE.Vector3().setFromMatrixPosition(o1.matrixWorld);
  let d = cible.clone().sub(S); let L = d.length(); const n = d.clone().normalize();
  L = Math.min(Math.max(L, Math.abs(l1 - l2) + 0.01), (l1 + l2) * 0.999);
  const a = (l1 * l1 + L * L - l2 * l2) / (2 * L); const h = Math.sqrt(Math.max(0, l1 * l1 - a * a));
  const pp = pole.clone().sub(n.clone().multiplyScalar(pole.dot(n))).normalize();
  const E = S.clone().add(n.clone().multiplyScalar(a)).add(pp.multiplyScalar(h));
  const T = S.clone().add(n.clone().multiplyScalar(L));
  o1.quaternion.identity(); viser(o1, E); o1.updateMatrixWorld(true);
  o2.quaternion.identity(); viser(o2, T);
}

// pose libre : marche, buste, tête ; renvoie les points de repos des mains (monde)
export function poser(P, e) {
  const { D, root, os, bras, jambes } = P;
  root.position.set(e.x, e.y || 0, e.z); root.rotation.set(0, e.cap || 0, 0);
  const court = !!e.court, marche = e.marche;
  // pieds (repère local du perso : +Z = devant)
  const pieds = {};
  for (const c of [-1, 1]) {
    const k = c < 0 ? 'g' : 'd';
    let p = V(c * D.hanL * 0.9, CHEV, 0), ang = 0;
    if (marche != null) {
      const fr = (((marche + (c < 0 ? 0.5 : 0)) % 1) + 1) % 1, demi = D.foulee / 4 * (court ? 1.3 : 1), lev = D.lev * (court ? 1.8 : 1);
      if (fr < 0.5) p.z = demi - (fr / 0.5) * 2 * demi;
      else { const s = (fr - 0.5) / 0.5; p.z = -demi + easeIO(s) * 2 * demi; p.y += Math.sin(Math.PI * s) * lev; ang = -0.35 * Math.sin(Math.PI * s) + (s > 0.8 ? -0.3 * (s - 0.8) / 0.2 : 0); }
    }
    if (e.genoux) { const g = e.genoux; p.z -= g * D.tibia * 0.95; p.y += g * 0.02; ang += g * 1.2; if (k === 'g') p.z -= g * 0.06; }
    if (e.pieds && e.pieds[k]) p.add(V(...e.pieds[k]));
    pieds[k] = { p, ang };
  }
  // hauteur de hanche : descend si une jambe n'atteint pas son pied (balancement naturel)
  const Lj = (D.cuisse + D.tibia) * 0.98;
  let hy = D.hanche - (e.accroupi || 0) * (D.cuisse + D.tibia) * 0.45;
  for (const k of ['g', 'd']) { const f = pieds[k].p, dx = f.x - (k === 'g' ? -1 : 1) * D.hanL, dz = f.z; hy = Math.min(hy, f.y + Math.sqrt(Math.max(0, Lj * Lj - dx * dx - dz * dz))); }
  if (e.genoux) hy = hy + (D.cuisse + 0.1 - hy) * e.genoux;
  if (marche == null) hy += Math.sin((e.t || 0) * 2) * 0.004;
  os.bassin.position.set(0, hy, (e.accroupi || 0) * -0.05);
  os.bassin.rotation.set(0, marche != null ? Math.sin(marche * Math.PI * 2) * 0.12 : 0, 0);
  const pen = e.penche != null ? e.penche : marche != null ? (court ? 0.28 : 0.07) : 0;
  os.buste.rotation.set(pen + (e.accroupi || 0) * 0.35, marche != null ? -Math.sin(marche * Math.PI * 2) * 0.2 : 0, e.roulis || 0);
  os.buste.position.y = 0.0;
  // tête
  const tt = e.tete || [0, 0, 0];
  os.tete.rotation.set(tt[0] - pen * 0.5, tt[1], tt[2]);
  root.updateMatrixWorld(true);
  // jambes : IK, genou vers l'avant
  for (const k of ['g', 'd']) {
    const J = jambes[k], f = pieds[k];
    const cible = root.localToWorld(f.p.clone());
    const pole = new THREE.Vector3(0, 0, 1).applyQuaternion(root.quaternion).add(V(0, 0.2, 0));
    ik(J.h, J.genou, D.cuisse, D.tibia, cible, pole);
    J.cheville.updateMatrixWorld(true);
    // pied à plat (dans le repère du perso) puis inclinaison
    const qr = new THREE.Quaternion().setFromEuler(new THREE.Euler(f.ang, 0, 0));
    const qw = root.quaternion.clone().multiply(qr);
    const qp = new THREE.Quaternion(); J.cheville.getWorldQuaternion(qp);
    J.pied.quaternion.copy(qp.invert().multiply(qw));
  }
  // mains au repos (monde), balancement en marchant
  const repos = {};
  for (const c of [-1, 1]) {
    const k = c < 0 ? 'g' : 'd';
    let loc;
    if (e.mainsLoc && e.mainsLoc[k]) loc = V(...e.mainsLoc[k]);
    else {
      const sw = marche != null ? -c * Math.cos(marche * Math.PI * 2) * (court ? 0.5 : 0.18) * (D.bras + D.avbras) : 0;
      const yb = D.hanche + D.buste - 0.05 - (D.bras + D.avbras + D.main) * (marche != null && court ? 0.62 : 0.96);
      loc = V(c * (D.epL + (court ? 0.0 : 0.025)), hy - D.hanche + yb + Math.abs(sw) * 0.25, sw + 0.02 + (court ? 0.08 : 0));
    }
    repos[k] = root.localToWorld(loc);
  }
  return repos;
}

// place les mains (monde) par IK ; coude vers l'extérieur et l'arrière
export function mains(P, cibles) {
  const { D, root, bras } = P;
  for (const k of ['g', 'd']) {
    const c = k === 'g' ? -1 : 1, B = bras[k];
    const pole = V(c * 0.3, -0.3, -1).applyQuaternion(root.quaternion); // coude vers l'arrière (bras naturels)
    ik(B.ep, B.coude, D.bras, D.avbras + D.main * 0.7, cibles[k], pole);
    B.poignet.quaternion.identity();
  }
}

// visage façon Monsieur Minuit : yeux ovales noirs pleins, sourcils en traits épais, petite bouche, pas de nez dessiné.
// X : paramètres d'expression continus (rigExpr) ; e.cligne, e.bouche (parole), e.regard [x,y]
export function visage(P, e) {
  const X = e.X, cl = Math.max(X.pH, e.cligne || 0), o = Math.max(X.bO, e.bouche || 0), [gx, gy] = e.regard || [0, 0];
  const cle = [X.sH, X.sI, cl, X.pB, X.bC, o, X.larmes, X.pup, gx, gy, e.t && X.larmes > 0.4 ? Math.floor(e.t * 12) : 0].map((v) => Math.round(v * 40)).join(',');
  if (cle === P.faceKey) return; P.faceKey = cle;
  const g = P.cv.getContext('2d'), W = 256; g.clearRect(0, 0, W, W);
  const N = '#121214'; g.fillStyle = N; g.strokeStyle = N; g.lineCap = 'round';
  const ey = 116 + gy * 4, ex = 33, rx = 12 * X.pup, ry = 19 * X.pup;
  for (const c of [-1, 1]) {
    const x = 128 + c * ex + gx * 5;
    // œil : ovale noir, se ferme par le haut (paupière) et par le bas (sourire des yeux)
    const ouv = Math.max(0, 1 - cl) * (1 - X.pB * 0.45);
    if (ouv < 0.12) { g.lineWidth = 5; g.beginPath(); const k = X.pB > 0.3 || X.bC > 0.5 ? -6 : 4; g.moveTo(x - 11, ey); g.quadraticCurveTo(x, ey + k, x + 11, ey); g.stroke(); }
    else { g.beginPath(); g.ellipse(x, ey + (1 - ouv) * ry * 0.5, rx, ry * ouv, 0, 0, Math.PI * 2); g.fill(); }
    if (X.larmes > 0.3 && ouv >= 0.12) { g.fillStyle = 'rgba(255,255,255,.85)'; g.beginPath(); g.arc(x - 3, ey - 5, 2.6, 0, 7); g.fill(); g.fillStyle = N; }
    // sourcil : trait épais, coin intérieur levé si triste, baissé si fâché
    const by = ey - 34 - X.sH * 10, xi = x - c * 6, xo = x + c * 19;
    g.lineWidth = 9; g.lineCap = 'butt'; g.beginPath(); g.moveTo(xi, by - X.sI * 7); g.lineTo(xo, by + X.sI * 3); g.stroke(); g.lineCap = 'round';
    // larmes
    if (X.larmes > 0.05) {
      g.strokeStyle = `rgba(120,190,235,${Math.min(1, X.larmes * 1.3)})`; g.lineWidth = 5; g.beginPath(); g.moveTo(x - 4, ey + 14); g.quadraticCurveTo(x - 8, ey + 30, x - 5, ey + 18 + X.larmes * 40); g.stroke(); g.strokeStyle = N;
      if (X.larmes > 0.4) { const ph = ((e.t || 0) * 0.8 + (c < 0 ? 0.4 : 0)) % 1; g.fillStyle = `rgba(150,205,245,${1 - ph})`; g.beginPath(); g.ellipse(x - 5, ey + 30 + X.larmes * 40 + ph * 30, 4, 6, 0, 0, 7); g.fill(); g.fillStyle = N; }
    }
  }
  // bouche
  const my = 180, w = 14 * X.bL * (1 + o * 0.15), cC = X.bC;
  if (o < 0.08) { g.lineWidth = 5; g.beginPath(); g.moveTo(128 - w, my - cC * 5); g.quadraticCurveTo(128, my + cC * 7, 128 + w, my - cC * 5); g.stroke(); }
  else { g.beginPath(); g.moveTo(128 - w, my - cC * 4); g.quadraticCurveTo(128, my - 3 + cC * 4, 128 + w, my - cC * 4); g.quadraticCurveTo(128, my + o * 26 + Math.max(0, cC) * 8, 128 - w, my - cC * 4); g.fill(); }
  // joues (léger)
  if (X.rouge > 0.1) { g.fillStyle = `rgba(230,120,120,${X.rouge * 0.35})`; for (const c of [-1, 1]) { g.beginPath(); g.ellipse(128 + c * 52, 150, 16, 9, 0, 0, 7); g.fill(); } }
  P.ftex.needsUpdate = true;
}
export const DIM3D = DIM;
