// Persos articulés en SVG (successeur de marionnette.js).
// rig(def, e) -> { svg, ancres }
//   Origine = milieu des pieds au sol, y vers le bas (unités SVG).
//   Squelette : hanche -> genou -> cheville (bottes), épaule -> coude -> poignet (main).
//   Les pieds posés restent collés au sol pendant la marche (cinématique inverse).
// e (pose) :
//   vue "face"|"dos"|"d"|"g" (d = 3/4 tourné vers la droite, g = miroir)
//   marche: phase en cycles (null = immobile), foulee: longueur d'un cycle (unités SVG), court: bool
//   bras: [arrière/gauche, avant/droit] en degrés (face : écarté du corps ; d/g : vers l'avant)
//   coudes: [g, d] flexion en degrés
//   mains: { g:[x,y], d:[x,y] } cibles de main (coordonnées finales), prioritaires sur bras/coudes
//   penche: inclinaison du buste (degrés, + = vers l'avant en d/g), accroupi: 0..1
//   tete: {rot, dy}, regard: [x,y], cligne: 0..1, bouche: 0..1 (parole), souffle: phase
//   expr: nom d'expression OU X: paramètres continus (voir EXPR), t: temps (larmes)
//   telephone: bool, calque: undefined | "corps" | "bras" (bras avant seuls, pour passer devant un autre perso)
(function () {
  const T = 9, NOIR = "#1b1b1f";
  const P = {
    enfant: { tete: 150, teteY: -770, epauleY: -575, ourletY: -245, epL: 105, ourL: 135, hanche: -300, cuisse: 136, tibia: 134,
      haut: 132, avbras: 120, main: 33, lb: 44, lj: 46, ecart: 36, foulee: 353, lev: 46 },
    adulte: { tete: 118, teteY: -1080, epauleY: -930, ourletY: -400, epL: 135, ourL: 150, hanche: -460, cuisse: 216, tibia: 214,
      haut: 205, avbras: 185, main: 38, lb: 50, lj: 52, ecart: 44, foulee: 588, lev: 62 },
  };
  const CHEV = -40; // hauteur de la cheville quand le pied est posé
  const trait = `stroke="${NOIR}" stroke-width="${T}" stroke-linejoin="round" stroke-linecap="round"`;
  const rad = (d) => (d * Math.PI) / 180;
  const dir = (a) => [Math.sin(rad(a)), Math.cos(rad(a))]; // 0° = vers le bas
  const add = (p, v, l) => [p[0] + v[0] * l, p[1] + v[1] * l];
  const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
  const lerp = (a, b, k) => a + (b - a) * k;
  const easeIO = (x) => (x < 0.5 ? 2 * x * x : 1 - Math.pow(-2 * x + 2, 2) / 2);
  const f = (n) => Math.round(n * 10) / 10;
  function ombrer(hex, k = 0.78) { const n = parseInt(hex.slice(1), 16); return "#" + [(n >> 16) & 255, (n >> 8) & 255, n & 255].map((v) => Math.round(v * k).toString(16).padStart(2, "0")).join(""); }

  // cinématique inverse à 2 segments ; choix(a, b) renvoie true pour garder le coude/genou a
  function ik(S, C, l1, l2, choix) {
    let dx = C[0] - S[0], dy = C[1] - S[1], d = Math.hypot(dx, dy) || 1e-3;
    const dm = (l1 + l2) * 0.999; if (d > dm) { dx *= dm / d; dy *= dm / d; d = dm; }
    const dmin = Math.abs(l1 - l2) + 1; if (d < dmin) { dx *= dmin / d; dy *= dmin / d; d = dmin; }
    const a = Math.acos(clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1));
    const b = Math.atan2(dy, dx);
    const J1 = [S[0] + Math.cos(b + a) * l1, S[1] + Math.sin(b + a) * l1];
    const J2 = [S[0] + Math.cos(b - a) * l1, S[1] + Math.sin(b - a) * l1];
    return [choix(J1, J2) ? J1 : J2, [S[0] + dx, S[1] + dy]];
  }
  const membre = (pts, coul, l) => {
    const d = "M" + pts.map((p) => f(p[0]) + " " + f(p[1])).join(" L");
    return `<path d="${d}" fill="none" stroke="${NOIR}" stroke-width="${l + 2 * T}" stroke-linecap="round" stroke-linejoin="round"/>` +
      `<path d="${d}" fill="none" stroke="${coul}" stroke-width="${l}" stroke-linecap="round" stroke-linejoin="round"/>`;
  };

  // ---------- expressions continues ----------
  // sH hauteur sourcils, sI coin intérieur levé (+ triste / - fâché), pH paupière haute fermée, pB paupière basse (sourire des yeux),
  // bC courbe bouche (-1..1), bO ouverture, bL largeur, larmes, rouge (joues), pup taille pupilles
  const BASE = { sH: 0, sI: 0, pH: 0.08, pB: 0, bC: 0.1, bO: 0, bL: 1, larmes: 0, rouge: 0, pup: 1 };
  const EXPR = {
    neutre: {},
    sourire: { sH: 0.15, pB: 0.35, bC: 1, bO: 0.18, bL: 1.2, rouge: 0.15 },
    rire: { sH: 0.3, pH: 0.1, pB: 0.65, bC: 1, bO: 0.65, bL: 1.3, rouge: 0.3 },
    triste: { sH: 0.1, sI: 1, pH: 0.1, bC: -0.7, bL: 0.7, pup: 1.1 },
    pleure: { sH: 0.25, sI: 1.3, pH: 0.08, pB: 0.1, bC: -0.9, bO: 0.25, bL: 0.8, larmes: 1, rouge: 0.6, pup: 1.15 },
    surpris: { sH: 1, sI: 0.3, pH: 0, bC: 0, bO: 0.45, bL: 0.55, pup: 0.75 },
    emu: { sH: 0.2, sI: 0.9, pH: 0.05, pB: 0.3, bC: 0.65, bO: 0.08, larmes: 0.7, rouge: 0.5 },
    peur: { sH: 0.8, sI: 1, pH: 0, bC: -0.5, bO: 0.3, bL: 0.9, pup: 0.7 },
    inquiet: { sH: 0.3, sI: 0.9, pH: 0.12, bC: -0.4, bL: 0.8 },
    determine: { sH: -0.3, sI: -0.6, pH: 0.28, bC: -0.1, bL: 0.9 },
    pensif: { sH: 0.1, sI: 0.4, pH: 0.15, bC: -0.15, bL: 0.7 },
    soulage: { sH: 0.2, sI: 0.6, pH: 0.1, pB: 0.35, bC: 0.6, bO: 0.05, larmes: 0.4, rouge: 0.3 },
    yeux_fermes: { pH: 1, bC: 0.3 },
  };
  const exprX = (nom) => Object.assign({}, BASE, EXPR[nom] || {});
  function melange(a, b, k) { const A = typeof a === "string" ? exprX(a) : a, B = typeof b === "string" ? exprX(b) : b, o = {}; for (const c in BASE) o[c] = lerp(A[c], B[c], k); return o; }

  let UID = 0;
  function visage(d, p, e, X) {
    UID++;
    const r = p.tete, cy = p.teteY, ex = r * 0.37, ey = cy + 8, er = r * 0.27;
    const tq = e.vue === "d" ? 1 : 0, dxv = tq * r * 0.3;
    let [gx, gy] = e.regard || [0, 0]; if (tq) gx = Math.max(gx, 0.4);
    const pH = clamp(Math.max(X.pH, e.cligne || 0), 0, 1), pB = clamp(X.pB, 0, 0.9);
    let s = `<g transform="translate(${f(dxv)} 0)">`;
    // joues
    const jo = 0.45 + X.rouge * 0.45, jr = r * (0.13 + X.rouge * 0.05);
    s += `<circle cx="${f(-r * 0.62 * (tq ? 0.7 : 1))}" cy="${f(cy + r * 0.38)}" r="${f(jr)}" fill="#f29a9a" opacity="${f(jo * 100) / 100}"/><circle cx="${f(r * 0.62 * (tq ? 0.85 : 1))}" cy="${f(cy + r * 0.38)}" r="${f(jr)}" fill="#f29a9a" opacity="${f(jo * 100) / 100}"/>`;
    if (d.taches) for (const [x, y] of [[-0.62, 0.22], [-0.52, 0.3], [-0.7, 0.3], [0.62, 0.22], [0.52, 0.3], [0.7, 0.3]]) s += `<circle cx="${f(x * r)}" cy="${f(cy + y * r)}" r="4" fill="#b0623e"/>`;
    for (const c of [-1, 1]) {
      const x = c * ex * (tq ? (c < 0 ? 0.72 : 0.9) : 1), rx = er * (tq && c < 0 ? 0.85 : 1), ry = er * 1.05;
      const id = `o${c < 0 ? "g" : "d"}${UID}`;
      if (pH > 0.9) {
        // œil fermé : arc (vers le haut si on sourit des yeux)
        const k = pB > 0.3 || X.bC > 0.5 ? -0.55 : 0.3;
        s += `<path d="M${f(x - rx * 0.85)} ${f(ey + 4)} Q${f(x)} ${f(ey + 4 + rx * k)} ${f(x + rx * 0.85)} ${f(ey + 4)}" fill="none" stroke="${NOIR}" stroke-width="${T}" stroke-linecap="round"/>`;
      } else {
        s += `<clipPath id="${id}"><ellipse cx="${f(x)}" cy="${f(ey)}" rx="${f(rx)}" ry="${f(ry)}"/></clipPath>`;
        s += `<ellipse cx="${f(x)}" cy="${f(ey)}" rx="${f(rx)}" ry="${f(ry)}" fill="#fff"/>`;
        const pr = er * 0.34 * X.pup, px = x + gx * rx * 0.42, py = ey + gy * ry * 0.3;
        s += `<g clip-path="url(#${id})"><circle cx="${f(px)}" cy="${f(py)}" r="${f(pr)}" fill="${NOIR}"/><circle cx="${f(px + pr * 0.38)}" cy="${f(py - pr * 0.38)}" r="${f(pr * 0.32)}" fill="#fff"/>`;
        if (X.larmes > 0.3) s += `<circle cx="${f(px - pr * 0.35)}" cy="${f(py + pr * 0.4)}" r="${f(pr * 0.16)}" fill="#fff" opacity=".9"/>`;
        // paupière haute (peau) et paupière basse
        const yh = ey - ry + pH * ry * 2;
        s += `<path d="M${f(x - rx - 6)} ${f(ey - ry - 8)} H${f(x + rx + 6)} V${f(yh)} Q${f(x)} ${f(yh + ry * 0.25)} ${f(x - rx - 6)} ${f(yh)} Z" fill="${d.peau}"/>`;
        if (pH > 0.12) s += `<path d="M${f(x - rx - 6)} ${f(yh)} Q${f(x)} ${f(yh + ry * 0.25)} ${f(x + rx + 6)} ${f(yh)}" fill="none" stroke="${NOIR}" stroke-width="6"/>`;
        if (pB > 0.05) {
          const yb = ey + ry - pB * ry * 1.3;
          s += `<path d="M${f(x - rx - 6)} ${f(ey + ry + 8)} H${f(x + rx + 6)} V${f(yb + ry * 0.2)} Q${f(x)} ${f(yb - ry * 0.25)} ${f(x - rx - 6)} ${f(yb + ry * 0.2)} Z" fill="${d.peau}"/>`;
          s += `<path d="M${f(x - rx - 6)} ${f(yb + ry * 0.2)} Q${f(x)} ${f(yb - ry * 0.25)} ${f(x + rx + 6)} ${f(yb + ry * 0.2)}" fill="none" stroke="${NOIR}" stroke-width="6"/>`;
        }
        s += `</g><ellipse cx="${f(x)}" cy="${f(ey)}" rx="${f(rx)}" ry="${f(ry)}" fill="none" stroke="${NOIR}" stroke-width="${T}"/>`;
      }
      // sourcils : coin intérieur (côté nez) levé si triste
      const by = ey - ry - 24 - X.sH * 24, xi = x - c * rx * 0.75, xo = x + c * rx * 0.75;
      const yi = by - X.sI * 16, yo = by + X.sI * 7;
      s += `<path d="M${f(xi)} ${f(yi)} Q${f(x)} ${f(Math.min(yi, yo) - 8)} ${f(xo)} ${f(yo)}" fill="none" stroke="${NOIR}" stroke-width="${T + 1}" stroke-linecap="round"/>`;
      // larmes
      if (X.larmes > 0.02) {
        const L = 30 + X.larmes * 70, a = clamp(X.larmes * 1.4, 0, 1);
        s += `<path d="M${f(x - 6)} ${f(ey + ry - 2)} Q${f(x - 12)} ${f(ey + ry + L * 0.6)} ${f(x - 4)} ${f(ey + ry + L)}" fill="none" stroke="#7cc4f0" stroke-width="10" stroke-linecap="round" opacity="${f(a * 80) / 100}"/>`;
        const ph = ((e.t || 0) * 0.9 + (c < 0 ? 0.4 : 0)) % 1, yg = ey + ry + L + ph * 60;
        if (X.larmes > 0.4) s += `<path d="M${f(x - 4)} ${f(yg - 16)} q-11 18 0 24 q11 -6 0 -24 z" fill="#9fd6f7" stroke="${NOIR}" stroke-width="4" opacity="${f(a * (1 - ph) * 100) / 100}"/>`;
      }
    }
    // nez
    s += `<path d="M-4 ${f(cy + r * 0.2)} q8 10 0 18" fill="none" stroke="${NOIR}" stroke-width="5" stroke-linecap="round"/>`;
    // bouche : coins + lèvres (courbe et ouverture continues)
    const my = cy + r * 0.52, o = clamp(Math.max(X.bO, e.bouche || 0), 0, 1), cC = X.bC;
    const w = r * 0.2 * X.bL * (1 + o * 0.1), yc = my - cC * r * 0.09;
    const yu = my + cC * r * 0.05 - o * r * 0.05;
    const yl = yu + o * r * 0.42 + Math.max(0, cC) * o * r * 0.15;
    if (o < 0.06) {
      s += `<path d="M${f(-w)} ${f(yc)} Q0 ${f(yu + cC * r * 0.08)} ${f(w)} ${f(yc)}" fill="none" stroke="${NOIR}" stroke-width="${T}" stroke-linecap="round"/>`;
    } else {
      s += `<clipPath id="bq${UID}"><path d="M${f(-w)} ${f(yc)} Q0 ${f(yu)} ${f(w)} ${f(yc)} Q0 ${f(yl)} ${f(-w)} ${f(yc)} Z"/></clipPath>`;
      s += `<path d="M${f(-w)} ${f(yc)} Q0 ${f(yu)} ${f(w)} ${f(yc)} Q0 ${f(yl)} ${f(-w)} ${f(yc)} Z" fill="#7a2230"/>`;
      s += `<g clip-path="url(#bq${UID})">`;
      if (cC > 0.4) s += `<rect x="${f(-w)}" y="${f(yu - 20)}" width="${f(2 * w)}" height="${f(22 + o * 8)}" fill="#fff"/>`;
      s += `<ellipse cx="0" cy="${f(yl)}" rx="${f(w * 0.55)}" ry="${f(o * r * 0.14)}" fill="#e56b7a"/></g>`;
      s += `<path d="M${f(-w)} ${f(yc)} Q0 ${f(yu)} ${f(w)} ${f(yc)} Q0 ${f(yl)} ${f(-w)} ${f(yc)} Z" fill="none" ${trait}/>`;
    }
    s += `</g>`;
    if (d.barbe) s += `<path transform="translate(${f(dxv * 0.6)} 0)" d="M${-r * 0.75} ${cy + r * 0.3} Q${-r * 0.6} ${cy + r * 0.95} 0 ${cy + r} Q${r * 0.6} ${cy + r * 0.95} ${r * 0.75} ${cy + r * 0.3} Q${r * 0.4} ${cy + r * 0.72} 0 ${cy + r * 0.72} Q${-r * 0.4} ${cy + r * 0.72} ${-r * 0.75} ${cy + r * 0.3} Z" fill="${d.cheveux}" opacity=".55"/>`;
    return s;
  }

  // ---------- vêtements et cheveux ----------
  function corps(d, p, dos) {
    const a = p.epauleY, b = p.ourletY;
    let s = `<path d="M${-p.epL} ${a + 20} Q${-p.epL} ${a} ${-p.epL + 30} ${a} L${p.epL - 30} ${a} Q${p.epL} ${a} ${p.epL} ${a + 20}
      L${p.ourL} ${b - 16} Q${p.ourL} ${b} ${p.ourL - 16} ${b} L${-p.ourL + 16} ${b} Q${-p.ourL} ${b} ${-p.ourL} ${b - 16} Z" fill="${d.manteau}" ${trait}/>`;
    s += s.replace(`fill="${d.manteau}" ${trait}`, `fill="url(#ombc)" stroke="none"`);
    if (dos) return s + `<path d="M0 ${a + 30} V${b}" stroke="${NOIR}" stroke-width="5" opacity=".35"/>`;
    if (d.taille === "enfant") for (let i = 0; i < 3; i++) s += `<rect x="-22" y="${a + 90 + i * 85}" width="44" height="14" rx="7" fill="#7a4b2a" stroke="${NOIR}" stroke-width="5"/>`;
    else s += `<line x1="0" y1="${a + 40}" x2="0" y2="${b}" stroke="${NOIR}" stroke-width="6"/>`;
    s += `<path d="M${-p.ourL + 30} ${b - 120} h80 v60 h-80 z M${p.ourL - 110} ${b - 120} h80 v60 h-80 z" fill="none" stroke="${NOIR}" stroke-width="6" stroke-linejoin="round"/>`;
    return s;
  }
  function echarpe(d, p, vue) {
    if (!d.echarpe) return `<path d="M-60 ${p.epauleY + 6} Q0 ${p.epauleY + 50} 60 ${p.epauleY + 6} L45 ${p.epauleY - 25} Q0 ${p.epauleY} -45 ${p.epauleY - 25} Z" fill="${d.col || d.manteau}" ${trait}/>`;
    const y = p.epauleY;
    let s = `<rect x="-88" y="${y - 40}" width="176" height="62" rx="28" fill="${d.echarpe}" ${trait}/>`;
    if (vue !== "dos") {
      s += `<path d="M18 ${y + 10} L72 ${y + 10} L66 ${y + 240} L24 ${y + 240} Z" fill="${d.echarpe}" ${trait}/>`;
      for (let i = 0; i < 4; i++) s += `<line x1="${30 + i * 11}" y1="${y + 240}" x2="${30 + i * 11}" y2="${y + 268}" stroke="${NOIR}" stroke-width="6" stroke-linecap="round"/>`;
    }
    return s;
  }
  function cheveuxArriere(d, p) {
    const r = p.tete, cy = p.teteY;
    if (d.coiffure === "carre") return `<path d="M${-r - 22} ${cy + 10} Q${-r - 30} ${cy - r - 10} 0 ${cy - r - 22} Q${r + 30} ${cy - r - 10} ${r + 22} ${cy + 10} L${r + 26} ${cy + r * 0.72} Q${r - 10} ${cy + r * 0.62} ${r - 26} ${cy + r * 0.78} L${-r + 26} ${cy + r * 0.78} Q${-r + 10} ${cy + r * 0.62} ${-r - 26} ${cy + r * 0.72} Z" fill="${d.cheveux}" ${trait}/>`;
    if (d.coiffure === "chignon") return `<circle cx="0" cy="${cy - r - 20}" r="${r * 0.42}" fill="${d.cheveux}" ${trait}/>`;
    if (d.coiffure === "boucles") return `<circle cx="${-r * 0.95}" cy="${cy - r * 0.75}" r="${r * 0.48}" fill="${d.cheveux}" ${trait}/><circle cx="${r * 0.95}" cy="${cy - r * 0.75}" r="${r * 0.48}" fill="${d.cheveux}" ${trait}/>`;
    return "";
  }
  function cheveuxAvant(d, p) {
    const r = p.tete, cy = p.teteY;
    if (d.coiffure === "carre")
      return `<path d="M${-r + 4} ${cy - 10} Q${-r - 4} ${cy - r - 4} 0 ${cy - r - 14} Q${r + 4} ${cy - r - 4} ${r - 4} ${cy - 10}
        L${r - 26} ${cy - 52} L${r - 52} ${cy - 30} L${r - 80} ${cy - 62} L${r - 112} ${cy - 34} L${0} ${cy - 66} L${-r + 112} ${cy - 34} L${-r + 80} ${cy - 62} L${-r + 52} ${cy - 30} L${-r + 26} ${cy - 52} Z" fill="${d.cheveux}" ${trait}/>`;
    if (d.coiffure === "garcon")
      return `<path d="M${-r - 6} ${cy - 6} Q${-r - 14} ${cy - r - 20} ${-r * 0.2} ${cy - r - 22} L${-r * 0.05} ${cy - r - 52} L${r * 0.18} ${cy - r - 20} L${r * 0.42} ${cy - r - 40} L${r * 0.5} ${cy - r - 8} Q${r + 14} ${cy - r * 0.8} ${r + 6} ${cy - 6}
        L${r - 18} ${cy - 40} L${r * 0.55} ${cy - r * 0.42} L${r * 0.3} ${cy - r * 0.62} L${0} ${cy - r * 0.45} L${-r * 0.35} ${cy - r * 0.66} L${-r * 0.6} ${cy - r * 0.42} L${-r + 18} ${cy - 40} Z" fill="${d.cheveux}" ${trait}/>`;
    if (d.coiffure === "court")
      return `<path d="M${-r + 2} ${cy - 18} Q${-r - 6} ${cy - r - 6} 0 ${cy - r - 18} Q${r + 6} ${cy - r - 6} ${r - 2} ${cy - 18} Q${r - 30} ${cy - r * 0.62} ${r * 0.1} ${cy - r * 0.6} Q${-r * 0.5} ${cy - r * 0.5} ${-r + 2} ${cy - 18} Z" fill="${d.cheveux}" ${trait}/>`;
    if (d.coiffure === "chignon")
      return `<path d="M${-r + 2} ${cy - 10} Q${-r - 4} ${cy - r - 4} 0 ${cy - r - 10} Q${r + 4} ${cy - r - 4} ${r - 2} ${cy - 10} Q${r * 0.4} ${cy - r * 0.7} ${-r * 0.2} ${cy - r * 0.62} Q${-r * 0.7} ${cy - r * 0.5} ${-r + 2} ${cy - 10} Z" fill="${d.cheveux}" ${trait}/>`;
    if (d.coiffure === "boucles")
      return `<path d="M${-r} ${cy - 20} Q${-r} ${cy - r - 10} 0 ${cy - r - 14} Q${r} ${cy - r - 10} ${r} ${cy - 20} Q${r * 0.5} ${cy - r * 0.55} 0 ${cy - r * 0.62} Q${-r * 0.5} ${cy - r * 0.55} ${-r} ${cy - 20} Z" fill="${d.cheveux}" ${trait}/>`;
    return "";
  }
  const botte = (A, ang, coul, lj, profil) => {
    const h = lj / 2 + 6, x0 = -h, x1 = h, yt = -30, ys = 40;
    const dd = profil
      ? `M${x0} ${yt} L${x1} ${yt} L${x1} ${ys - 30} Q${x1 + 40} ${ys - 34} ${x1 + 44} ${ys - 10} Q${x1 + 44} ${ys} ${x1 + 30} ${ys} L${x0 + 8} ${ys} Q${x0} ${ys} ${x0} ${ys - 8} Z`
      : `M${x0} ${yt} L${x1} ${yt} L${x1 + 8} ${ys - 14} Q${x1 + 8} ${ys} ${x1 - 6} ${ys} L${x0 + 6} ${ys} Q${x0 - 8} ${ys} ${x0 - 8} ${ys - 14} Z`;
    return `<path transform="translate(${f(A[0])} ${f(A[1])}) rotate(${f(ang)})" d="${dd}" fill="${coul}" ${trait}/>`;
  };

  const DEFS = `<defs><radialGradient id="omb" cx="0.36" cy="0.3" r="0.8"><stop offset="0" stop-color="#fff" stop-opacity=".22"/><stop offset=".55" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".2"/></radialGradient>
    <linearGradient id="ombc" x1="0" y1="0" x2="1" y2="0.3"><stop offset="0" stop-color="#fff" stop-opacity=".12"/><stop offset=".5" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".22"/></linearGradient></defs>`;

  const miroirPt = (q) => (q ? [-q[0], q[1]] : q);
  function rig(d, e) {
    const p = P[d.taille];
    if (e.vue === "g") {
      const m = e.mains || {};
      const r = rig(d, Object.assign({}, e, { vue: "d", regard: e.regard ? [-e.regard[0], e.regard[1]] : null, mains: { g: miroirPt(m.g), d: miroirPt(m.d) } }));
      const A = {}; for (const k in r.ancres) A[k] = miroirPt(r.ancres[k]);
      return { svg: `<g transform="scale(-1 1)">${r.svg}</g>`, ancres: A };
    }
    const vue = e.vue || "face", tq = vue === "d", dos = vue === "dos";
    const X = e.X || exprX(e.expr || "neutre");
    const L = (p.cuisse + p.tibia) * 0.97;
    const marche = e.marche, court = !!e.court;

    // --- pieds ---
    const pieds = []; // [cheville, angle botte]
    for (const c of [-1, 1]) {
      let A = [tq ? c * 14 : c * p.ecart, CHEV], ang = 0;
      if (marche != null) {
        const fr = (((marche + (c < 0 ? 0.5 : 0)) % 1) + 1) % 1;
        const demi = (e.foulee || p.foulee) / 4 * (court ? 1.25 : 1), lev = p.lev * (court ? 1.7 : 1);
        if (tq) {
          if (fr < 0.5) A = [A[0] + demi - (fr / 0.5) * 2 * demi, CHEV];
          else { const s = (fr - 0.5) / 0.5; A = [A[0] - demi + easeIO(s) * 2 * demi, CHEV - Math.sin(Math.PI * s) * lev]; ang = -14 * Math.sin(Math.PI * s) + (s < 0.25 ? 12 * (1 - s / 0.25) : 0); }
        } else if (fr >= 0.5) { const s = (fr - 0.5) / 0.5; A = [A[0], CHEV - Math.sin(Math.PI * s) * lev * 0.65]; }
      }
      if (e.pieds && e.pieds[c < 0 ? 0 : 1]) A = [A[0] + e.pieds[c < 0 ? 0 : 1][0], A[1] + e.pieds[c < 0 ? 0 : 1][1]];
      pieds.push([A, ang]);
    }
    // --- hanche : descend si une jambe ne peut pas atteindre son pied (balancement naturel), ou accroupi ---
    const hx = (e.hanche || [0, 0])[0];
    let hy = p.hanche + (e.accroupi || 0) * (p.cuisse + p.tibia) * 0.5 + (e.hanche || [0, 0])[1];
    const ecH = tq ? 10 : p.ecart;
    for (let i = 0; i < 2; i++) { const A = pieds[i][0], jx = hx + (i ? 1 : -1) * ecH, dx = A[0] - jx; hy = Math.max(hy, A[1] - Math.sqrt(Math.max(0, L * L - dx * dx))); }
    hy += marche == null ? Math.sin((e.souffle || 0) * Math.PI * 2) * 2 : 0;
    const dyc = hy - p.hanche;
    // repère du haut du corps : translate (hx, dyc) puis rotation "penche" autour de la hanche
    const pen = e.penche != null ? e.penche : marche != null && tq ? (court ? 9 : 4) : 0;
    const H = [hx, hy];
    const haut = (q) => { const x = q[0], y = q[1] - p.hanche, a = rad(pen); return [H[0] + x * Math.cos(a) - y * Math.sin(a), H[1] + x * Math.sin(a) + y * Math.cos(a)]; };
    const trHaut = `translate(${f(hx)} ${f(dyc)}) rotate(${f(pen)} 0 ${p.hanche})`;

    // --- jambes ---
    const jambes = [];
    for (let i = 0; i < 2; i++) {
      const c = i ? 1 : -1, J = [hx + c * ecH, hy + 8], A = pieds[i][0];
      const [G, A2] = ik(J, A, p.cuisse, p.tibia, (a, b) => (tq ? a[0] > b[0] : c * a[0] > c * b[0]));
      // de face / de dos : jambe presque droite, le genou ne s'écarte que si on s'accroupit
      const Gf = tq ? G : [lerp((J[0] + A2[0]) / 2, G[0], Math.min(1, 0.15 + (e.accroupi || 0) * 2)), lerp((J[1] + A2[1]) / 2, G[1], Math.min(1, 0.15 + (e.accroupi || 0) * 2))];
      jambes.push({ J, G: Gf, A: A2, ang: pieds[i][1], c });
    }
    // --- bras ---
    const xE = tq ? [-p.epL * 0.5, p.epL * 0.42] : dos ? [-(p.epL + 2), p.epL + 2] : [-(p.epL - 14), p.epL - 14];
    const brasP = [];
    let [bg, bd] = e.bras || [tq ? 4 : 6, tq ? 4 : 6];
    let [cg, cd] = e.coudes || [10, 10];
    if (marche != null && !e.bras) {
      const w = Math.cos(Math.PI * 2 * marche) * (court ? 48 : 26);
      if (tq) { bg = w; bd = -w; cg = (court ? 70 : 18) + Math.max(0, w) * 0.5; cd = (court ? 70 : 18) + Math.max(0, -w) * 0.5; }
      else { bg = 6 + w * 0.15; bd = 6 - w * 0.15; }
    }
    const mains = e.mains || {};
    for (let i = 0; i < 2; i++) {
      const c = i ? 1 : -1, S = haut([xE[i], p.epauleY + 32]);
      const ab = i ? bd : bg, cb = i ? cd : cg, cible = i ? mains.d : mains.g;
      let C, W;
      if (cible) {
        [C, W] = ik(S, cible, p.haut, p.avbras, (a, b) => (tq ? a[1] > b[1] : c * a[0] + a[1] * 0.3 > c * b[0] + b[1] * 0.3));
      } else {
        const au = (tq ? ab : c * ab) + pen, af = au + (tq ? cb : -c * cb);
        C = add(S, dir(au), p.haut); W = add(C, dir(af), p.avbras);
      }
      const v = [W[0] - C[0], W[1] - C[1]], lv = Math.hypot(...v) || 1;
      const M = [W[0] + (v[0] / lv) * p.main * 0.55, W[1] + (v[1] / lv) * p.main * 0.55];
      brasP.push({ S, C, W, M, c, ang: (Math.atan2(v[1], v[0]) * 180) / Math.PI });
    }
    const dessBras = (b) => {
      let s = membre([b.S, b.C, b.W], b.c < 0 && tq ? ombrer(d.manteau, 0.85) : d.manteau, p.lb);
      s += `<g transform="translate(${f(b.M[0])} ${f(b.M[1])}) rotate(${f(b.ang - 90)})"><ellipse cx="${f(b.c * (tq ? 1 : -1) * p.main * 0.62)}" cy="${f(-p.main * 0.25)}" rx="${f(p.main * 0.4)}" ry="${f(p.main * 0.3)}" fill="${d.peau}" ${trait}/><circle cx="0" cy="0" r="${p.main}" fill="${d.peau}" ${trait}/></g>`;
      if (e.telephone && b.c > 0) s += `<rect transform="translate(${f(b.M[0])} ${f(b.M[1])}) rotate(${f(b.ang - 90)})" x="-26" y="-50" width="52" height="88" rx="10" fill="#2a2e3a" ${trait}/>`;
      return s;
    };
    const dessJambe = (j) => membre([j.J, j.G, j.A], j.c < 0 && tq ? ombrer(d.pantalon) : d.pantalon, p.lj) + botte(j.A, j.ang, j.c < 0 && tq ? ombrer(d.bottes, 0.85) : d.bottes, p.lj, tq);

    // --- ancres (coordonnées SVG) ---
    const yMil = p.epauleY + (p.ourletY - p.epauleY) * 0.35;
    const ancres = {
      main_g: brasP[0].M, main_d: brasP[1].M, epaule_g: brasP[0].S, epaule_d: brasP[1].S,
      dos: haut([tq ? -p.epL * 0.84 * 0.92 : 0, yMil]), ventre: haut([tq ? p.epL * 0.84 * 0.92 : 0, yMil]),
      taille: haut([0, p.ourletY - 60]), cou: haut([0, p.epauleY - 10]), tete: haut([0, p.teteY]), hanche: H,
    };
    if (e.calque === "main") { // la main avant seule (posée sur un autre perso, le bras passe derrière lui)
      const b = brasP[tq ? 1 : 0], b2 = brasP[1];
      const m = (x) => `<g transform="translate(${f(x.M[0])} ${f(x.M[1])}) rotate(${f(x.ang - 90)})"><circle cx="0" cy="0" r="${p.main}" fill="${d.peau}" ${trait}/></g>`;
      return { svg: tq ? m(b) : m(brasP[0]) + m(b2), ancres };
    }
    if (e.calque === "bras") return { svg: tq ? dessBras(brasP[1]) : dessBras(brasP[0]) + dessBras(brasP[1]), ancres };
    const sansBras = e.calque === "corps";

    // --- tête ---
    const tt = e.tete || { rot: 0, dy: 0 };
    const pivot = `0 ${p.epauleY - 10}`;
    let tete = `<g transform="translate(0 ${f(tt.dy || 0)}) rotate(${f(tt.rot || 0)} ${pivot})">`;
    if (dos) {
      const bas = ["garcon", "court"].includes(d.coiffure) ? 0.3 : 0.8, r = p.tete, cy = p.teteY;
      tete += `<circle cx="0" cy="${cy}" r="${r}" fill="${d.peau}" ${trait}/>` + cheveuxArriere(d, p);
      tete += `<path d="M${-r - 18} ${cy + 20} Q${-r - 26} ${cy - r - 14} 0 ${cy - r - 22} Q${r + 26} ${cy - r - 14} ${r + 18} ${cy + 20} Q${r + 10} ${cy + r * bas} 0 ${cy + r * bas} Q${-r - 10} ${cy + r * bas} ${-r - 18} ${cy + 20} Z" fill="${d.cheveux}" ${trait}/>`;
    } else {
      tete += cheveuxArriere(d, p) + `<circle cx="0" cy="${p.teteY}" r="${p.tete}" fill="${d.peau}" ${trait}/>`;
      if (tq) tete += `<ellipse cx="${-p.tete + 4}" cy="${p.teteY + 14}" rx="18" ry="26" fill="${d.peau}" ${trait}/>`;
      else tete += `<ellipse cx="${-p.tete}" cy="${p.teteY + 14}" rx="18" ry="26" fill="${d.peau}" ${trait}/><ellipse cx="${p.tete}" cy="${p.teteY + 14}" rx="18" ry="26" fill="${d.peau}" ${trait}/>`;
      tete += `<circle cx="0" cy="${p.teteY}" r="${p.tete - T / 2}" fill="${d.peau}"/><circle cx="0" cy="${p.teteY}" r="${p.tete - T / 2}" fill="url(#omb)"/>`;
      tete += visage(d, p, e, X) + (tq ? `<g transform="translate(${-p.tete * 0.08} 0)">${cheveuxAvant(d, p)}</g>` : cheveuxAvant(d, p));
    }
    tete += `</g>`;
    const buste = tq ? `<g transform="scale(0.84 1)">${corps(d, p)}${echarpe(d, p, "face")}</g>` : corps(d, p, dos) + echarpe(d, p, vue);

    if (e.calque === "tete") return { svg: DEFS + `<g transform="${trHaut}">${tete}</g>`, ancres };
    if (e.sansTete) tete = "";
    let s = DEFS + `<g>`;
    if (tq) {
      s += (sansBras ? "" : "") + dessBras(brasP[0]) + dessJambe(jambes[0]) + dessJambe(jambes[1]);
      s += `<g transform="${trHaut}">${buste}${tete}</g>`;
      if (!sansBras) s += dessBras(brasP[1]);
    } else {
      s += dessJambe(jambes[0]) + dessJambe(jambes[1]);
      if (dos && !sansBras) s += dessBras(brasP[0]) + dessBras(brasP[1]);
      s += `<g transform="${trHaut}">${buste}${tete}</g>`;
      if (!dos && !sansBras) s += dessBras(brasP[0]) + dessBras(brasP[1]);
    }
    return { svg: s + `</g>`, ancres };
  }
  window.rig = rig;
  // visage seul (pour les persos 3D) : SVG carré centré sur la tête, fond transparent
  window.rigVisage = function (d, e, X) {
    const p = P[d.taille], r = p.tete, b = r * 1.1;
    return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${-b} ${p.teteY - b} ${2 * b} ${2 * b}" width="512" height="512">${visage(Object.assign({}, d, { barbe: false }), p, Object.assign({}, e, { vue: "face" }), X || exprX(e.expr || "neutre"))}</svg>`;
  };
  window.rigExpr = { EXPR, exprX, melange };
  window.RIG_P = P;
})();
