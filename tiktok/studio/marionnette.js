// Marionnettes en SVG : traits noirs épais, aplats, grosse tête, grands yeux ronds.
// marionnette(def, etat) -> chaîne SVG (<g>) dessinée autour de l'origine = milieu des pieds.
// def : { taille: "enfant"|"adulte", peau, cheveux, coiffure: "carre"|"court"|"chignon"|"boucles",
//         manteau, pantalon, bottes, echarpe?, barbe? }
// etat : { vue: "face"|"dos", expr: "neutre"|"sourire"|"triste"|"pleure"|"surpris"|"emu",
//          bouche: 0..1 (parle), cligne: 0..1, regard: [x,y] -1..1, bras: [gauche, droit] en degrés,
//          marche: phase ou null, souffle: 0..1, telephone: bool }
(function () {
  const T = 9; // épaisseur du trait
  const NOIR = "#1b1b1f";
  const P = {
    enfant: { tete: 150, teteY: -770, epauleY: -575, ourletY: -245, epL: 105, ourL: 135, bras: 250, jambeL: 30, piedY: 0 },
    adulte: { tete: 118, teteY: -1080, epauleY: -930, ourletY: -400, epL: 135, ourL: 150, bras: 400, jambeL: 36, piedY: 0 },
  };
  const trait = `stroke="${NOIR}" stroke-width="${T}" stroke-linejoin="round" stroke-linecap="round"`;

  function jambes(d, p, e, profil) {
    const m = e.marche == null ? null : e.marche * Math.PI * 2;
    const haut = p.ourletY + 20, bas = -70;
    const botte = (x) => `<path d="M${x - p.jambeL - 6} ${bas} h${p.jambeL * 2 + 12} v62 q0 8 -8 8 h-${p.jambeL * 2 + 30} q-14 0 -14 -14 q0 -20 26 -24 z" fill="${d.bottes}" ${trait}/>`;
    let s = "";
    if (profil) {
      // de profil (tourné vers la droite) : les jambes avancent et reculent autour de la hanche
      const amp = e.court ? 38 : 26;
      for (const c of [-1, 1]) { // -1 = jambe arrière, 1 = jambe avant
        const ph = m == null ? 0 : Math.sin(m + (c < 0 ? Math.PI : 0));
        const a = -ph * amp, lev = m == null ? 0 : Math.max(0, Math.cos(m + (c < 0 ? Math.PI : 0))) * (e.court ? 34 : 20);
        const x = c * 10;
        s += `<g transform="rotate(${a} ${x} ${haut}) translate(0 ${-lev})">
          <rect x="${x - p.jambeL}" y="${haut}" width="${p.jambeL * 2}" height="${bas - haut + 10}" rx="12" fill="${c < 0 ? ombrer(d.pantalon) : d.pantalon}" ${trait}/>
          <g transform="translate(${2 * x} 0) scale(-1 1)">${botte(x)}</g></g>`;
      }
      return s;
    }
    // de face / de dos : les jambes restent droites, les pieds se lèvent l'un après l'autre
    for (const c of [-1, 1]) {
      const x = c * (p.jambeL + 8);
      const lev = m == null ? 0 : Math.max(0, Math.sin(m + (c < 0 ? 0 : Math.PI))) * (e.court ? 40 : 24);
      s += `<g transform="translate(0 ${-lev})">
        <rect x="${x - p.jambeL}" y="${haut}" width="${p.jambeL * 2}" height="${bas - haut + 10}" rx="12" fill="${d.pantalon}" ${trait}/>${botte(x)}</g>`;
    }
    return s;
  }
  function ombrer(hex) { const n = parseInt(hex.slice(1), 16); const f = (v) => Math.round(v * 0.78); return "#" + [(n >> 16) & 255, (n >> 8) & 255, n & 255].map((v) => f(v).toString(16).padStart(2, "0")).join(""); }

  function brasG(d, p, cote, angle, e, xForce) {
    const x = xForce != null ? xForce : cote * (p.epL - 12), y = p.epauleY + 30;
    const L = p.bras, w = d.taille === "enfant" ? 30 : 34;
    let s = `<g transform="rotate(${-cote * angle} ${x} ${y})">
      <rect x="${x - w}" y="${y - 10}" width="${w * 2}" height="${L}" rx="${w}" fill="${d.manteau}" ${trait}/>
      <circle cx="${x}" cy="${y + L + 8}" r="${w * 0.95}" fill="${d.peau}" ${trait}/>`;
    if (e.telephone && cote === 1) s += `<rect x="${x - 26}" y="${y + L - 40}" width="52" height="88" rx="10" fill="#2a2e3a" ${trait}/>`;
    return s + `</g>`;
  }

  function corps(d, p) {
    const a = p.epauleY, b = p.ourletY;
    let s = `<path d="M${-p.epL} ${a + 20} Q${-p.epL} ${a} ${-p.epL + 30} ${a} L${p.epL - 30} ${a} Q${p.epL} ${a} ${p.epL} ${a + 20}
      L${p.ourL} ${b - 16} Q${p.ourL} ${b} ${p.ourL - 16} ${b} L${-p.ourL + 16} ${b} Q${-p.ourL} ${b} ${-p.ourL} ${b - 16} Z" fill="${d.manteau}" ${trait}/>`;
    s += s.replace(`fill="${d.manteau}" ${trait}`, `fill="url(#ombc)" stroke="none"`);
    // boutons-bûchettes du duffle-coat ou fermeture
    if (d.taille === "enfant") for (let i = 0; i < 3; i++) {
      const y = a + 90 + i * 85;
      s += `<rect x="-22" y="${y}" width="44" height="14" rx="7" fill="#7a4b2a" ${trait.replace(T, 5)}/>`;
    } else s += `<line x1="0" y1="${a + 40}" x2="0" y2="${b}" stroke="${NOIR}" stroke-width="6"/>`;
    // poches
    s += `<path d="M${-p.ourL + 30} ${b - 120} h80 v60 h-80 z M${p.ourL - 110} ${b - 120} h80 v60 h-80 z" fill="none" stroke="${NOIR}" stroke-width="6" stroke-linejoin="round"/>`;
    return s;
  }

  function echarpe(d, p, vue) {
    if (!d.echarpe) {
      // col
      return `<path d="M-60 ${p.epauleY + 6} Q0 ${p.epauleY + 50} 60 ${p.epauleY + 6} L45 ${p.epauleY - 25} Q0 ${p.epauleY} -45 ${p.epauleY - 25} Z" fill="${d.col || d.manteau}" ${trait}/>`;
    }
    const y = p.epauleY;
    let s = `<rect x="-88" y="${y - 40}" width="176" height="62" rx="28" fill="${d.echarpe}" ${trait}/>`;
    if (vue === "face") {
      s += `<path d="M18 ${y + 10} L72 ${y + 10} L66 ${y + 240} L24 ${y + 240} Z" fill="${d.echarpe}" ${trait}/>`;
      for (let i = 0; i < 4; i++) s += `<line x1="${30 + i * 11}" y1="${y + 240}" x2="${30 + i * 11}" y2="${y + 268}" stroke="${NOIR}" stroke-width="6" stroke-linecap="round"/>`;
      s += `<line x1="22" y1="${y + 150}" x2="68" y2="${y + 150}" stroke="${NOIR}" stroke-width="4" opacity=".35"/>`;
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
    if (d.coiffure === "carre") // frange en mèches
      return `<path d="M${-r + 4} ${cy - 10} Q${-r - 4} ${cy - r - 4} 0 ${cy - r - 14} Q${r + 4} ${cy - r - 4} ${r - 4} ${cy - 10}
        L${r - 26} ${cy - 52} L${r - 52} ${cy - 30} L${r - 80} ${cy - 62} L${r - 112} ${cy - 34} L${0} ${cy - 66} L${-r + 112} ${cy - 34} L${-r + 80} ${cy - 62} L${-r + 52} ${cy - 30} L${-r + 26} ${cy - 52} Z" fill="${d.cheveux}" ${trait}/>
        <path d="M-20 ${cy - r - 12} q10 -30 34 -34 M10 ${cy - r - 12} q16 -22 40 -18" fill="none" stroke="${NOIR}" stroke-width="7" stroke-linecap="round"/>`;
    if (d.coiffure === "garcon") // cheveux courts en épis, petite frange de côté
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

  function visage(d, p, e) {
    const r = p.tete, cy = p.teteY, ex = r * 0.37, ey = cy + 8, er = r * 0.27;
    const tq = e.vue === "d" ? 1 : 0, dxv = tq * r * 0.3; // 3/4 : traits poussés vers la droite
    let [gx, gy] = e.regard || [0, 0]; if (tq) gx = Math.max(gx, 0.5);
    const ouv = 1 - (e.cligne || 0);
    let s = "";
    // joues + taches de rousseur
    s += `<g transform="translate(${dxv} 0)">`;
    s += `<circle cx="${-r * 0.62 * (tq ? 0.7 : 1)}" cy="${cy + r * 0.38}" r="${r * 0.13}" fill="#f29a9a" opacity=".55"/><circle cx="${r * 0.62 * (tq ? 0.85 : 1)}" cy="${cy + r * 0.38}" r="${r * 0.13}" fill="#f29a9a" opacity=".55"/>`;
    if (d.taches) for (const [x, y] of [[-0.62, 0.22], [-0.52, 0.3], [-0.7, 0.3], [0.62, 0.22], [0.52, 0.3], [0.7, 0.3]])
      s += `<circle cx="${x * r}" cy="${cy + y * r}" r="4" fill="#b0623e"/>`;
    // yeux
    for (const c of [-1, 1]) {
      const x = c * ex * (tq ? (c < 0 ? 0.72 : 0.9) : 1);
      if (ouv < 0.25 || e.expr === "emu") {
        s += `<path d="M${x - er * 0.8} ${ey} Q${x} ${ey + (e.expr === "emu" ? -er * 0.5 : er * 0.25)} ${x + er * 0.8} ${ey}" fill="none" stroke="${NOIR}" stroke-width="${T}" stroke-linecap="round"/>`;
      } else {
        s += `<ellipse cx="${x}" cy="${ey}" rx="${er}" ry="${er * ouv * (e.expr === "surpris" ? 1.12 : 1)}" fill="#fff" ${trait}/>`;
        const pr = e.expr === "surpris" ? er * 0.26 : er * 0.33;
        s += `<circle cx="${x + gx * er * 0.42}" cy="${ey + gy * er * 0.3}" r="${pr * Math.min(1, ouv * 1.4)}" fill="${NOIR}"/>`;
        s += `<circle cx="${x + gx * er * 0.42 + pr * 0.35}" cy="${ey + gy * er * 0.3 - pr * 0.35}" r="${pr * 0.3}" fill="#fff"/>`;
      }
      // sourcils
      const by = ey - er - 22, inc = { triste: -14, pleure: -16, surpris: 0, sourire: 0, neutre: 2, emu: -8 }[e.expr] ?? 0;
      const yb = (e.expr === "surpris" ? by - 14 : by) - (e.sourcils || 0) * 20;
      s += `<line x1="${x - er * 0.7}" y1="${yb + (c < 0 ? -inc : inc) * -0.5}" x2="${x + er * 0.7}" y2="${yb + (c < 0 ? inc : -inc) * -0.5}" stroke="${NOIR}" stroke-width="${T}" stroke-linecap="round"/>`;
    }
    // nez
    s += `<path d="M-4 ${cy + r * 0.2} q8 10 0 18" fill="none" stroke="${NOIR}" stroke-width="5" stroke-linecap="round"/>`;
    // bouche
    const my = cy + r * 0.5, o = e.bouche || 0;
    if (o > 0.05) {
      s += `<ellipse cx="0" cy="${my}" rx="${r * 0.16 + o * 6}" ry="${4 + o * r * 0.16}" fill="#7a2230" ${trait}/>`;
      if (o > 0.4) s += `<ellipse cx="0" cy="${my + o * r * 0.08}" rx="${r * 0.08}" ry="${o * r * 0.05}" fill="#e56b7a"/>`;
    } else if (e.expr === "sourire" || e.expr === "emu") {
      s += `<path d="M${-r * 0.2} ${my - 6} Q0 ${my + r * 0.2} ${r * 0.2} ${my - 6} Z" fill="#7a2230" ${trait}/>`;
    } else if (e.expr === "triste" || e.expr === "pleure") {
      s += `<path d="M${-r * 0.14} ${my + 10} Q0 ${my - 12} ${r * 0.14} ${my + 10}" fill="none" stroke="${NOIR}" stroke-width="${T}" stroke-linecap="round"/>`;
    } else if (e.expr === "surpris") {
      s += `<ellipse cx="0" cy="${my}" rx="${r * 0.08}" ry="${r * 0.1}" fill="#7a2230" ${trait}/>`;
    } else {
      s += `<path d="M${-r * 0.12} ${my} Q0 ${my + 8} ${r * 0.12} ${my}" fill="none" stroke="${NOIR}" stroke-width="${T}" stroke-linecap="round"/>`;
    }
    if (e.expr === "pleure" || e.expr === "emu") {
      const k = e.expr === "emu" ? 1 : -1;
      s += `<path d="M${k * ex} ${ey + er + 4} q-14 30 0 44 q14 -14 0 -44 z" fill="#7cc4f0" ${trait.replace(T, 5)}/>`;
    }
    s += `</g>`;
    if (d.barbe) s += `<path transform="translate(${dxv * 0.6} 0)"  d="M${-r * 0.75} ${cy + r * 0.3} Q${-r * 0.6} ${cy + r * 0.95} 0 ${cy + r} Q${r * 0.6} ${cy + r * 0.95} ${r * 0.75} ${cy + r * 0.3} Q${r * 0.4} ${cy + r * 0.72} 0 ${cy + r * 0.72} Q${-r * 0.4} ${cy + r * 0.72} ${-r * 0.75} ${cy + r * 0.3} Z" fill="${d.cheveux}" opacity=".55"/>`;
    return s;
  }

  const DEFS = `<defs><radialGradient id="omb" cx="0.36" cy="0.3" r="0.8"><stop offset="0" stop-color="#fff" stop-opacity=".22"/><stop offset=".55" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".2"/></radialGradient>
    <linearGradient id="ombc" x1="0" y1="0" x2="1" y2="0.3"><stop offset="0" stop-color="#fff" stop-opacity=".12"/><stop offset=".5" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".22"/></linearGradient></defs>`;
  window.marionnette = function (d, e) {
    const p = P[d.taille];
    const vueIn = e.vue || "face";
    if (vueIn === "g") return `<g transform="scale(-1 1)">` + window.marionnette(d, Object.assign({}, e, { vue: "d", regard: e.regard ? [-e.regard[0], e.regard[1]] : null })) + `</g>`;
    const vue = vueIn, tq = vue === "d";
    const bob = e.marche == null ? Math.sin((e.souffle || 0) * Math.PI * 2) * 3 : Math.abs(Math.sin(e.marche * Math.PI * 2)) * -14;
    let [ag, ad] = e.bras || [6, 6];
    if (e.marche != null && !e.bras) {
      const w = Math.sin(e.marche * Math.PI * 2) * (e.court ? 40 : 22);
      if (tq) { ag = 6 + w; ad = 6 + w; } else { ag += w * 0.5; ad -= w * 0.5; }
    }
    // de profil en marchant : bras près de l'axe du corps
    const xBG = tq && e.marche != null ? -p.epL * 0.1 : tq ? -(p.epL - 12) * 0.8 : null;
    const xBD = tq && e.marche != null ? p.epL * 0.2 : tq ? (p.epL - 12) * 0.86 : null;
    if (e.calque === "bras") return `<g transform="translate(0 ${bob})">` + brasG(d, p, -1, ag, e, xBG) + brasG(d, p, 1, ad, e, xBD) + `</g>`;
    const avecBras = e.calque !== "sans_bras";
    let s = DEFS + `<g>`;
    s += jambes(d, p, e, tq && e.marche != null);
    s += `<g transform="translate(0 ${bob})">`;
    if (vue === "dos") {
      s += (avecBras ? brasG(d, p, -1, ag, e) + brasG(d, p, 1, ad, e) : "") + corps(d, p) + echarpe(d, p, vue);
      const tt = e.tete || { rot: 0, dy: 0 }, bas = ["garcon", "court"].includes(d.coiffure) ? 0.3 : 0.8;
      s += `<g transform="translate(0 ${tt.dy}) rotate(${tt.rot} 0 ${p.epauleY - 10})">`;
      s += `<circle cx="0" cy="${p.teteY}" r="${p.tete}" fill="${d.peau}" ${trait}/>`;
      s += cheveuxArriere(d, p);
      s += `<path d="M${-p.tete - 18} ${p.teteY + 20} Q${-p.tete - 26} ${p.teteY - p.tete - 14} 0 ${p.teteY - p.tete - 22} Q${p.tete + 26} ${p.teteY - p.tete - 14} ${p.tete + 18} ${p.teteY + 20} Q${p.tete + 10} ${p.teteY + p.tete * bas} 0 ${p.teteY + p.tete * bas} Q${-p.tete - 10} ${p.teteY + p.tete * bas} ${-p.tete - 18} ${p.teteY + 20} Z" fill="${d.cheveux}" ${trait}/></g>`;
    } else {
      if (tq && avecBras) s += brasG(d, p, -1, ag, e, xBG); // bras arrière derrière le corps
      s += tq ? `<g transform="scale(0.84 1)">` + corps(d, p) + echarpe(d, p, "face") + `</g>` : corps(d, p) + echarpe(d, p, vue);
      const tt = e.tete || { rot: 0, dy: 0 };
      s += `<g transform="translate(0 ${tt.dy}) rotate(${tt.rot} 0 ${p.epauleY - 10})">`;
      s += cheveuxArriere(d, p);
      s += `<circle cx="0" cy="${p.teteY}" r="${p.tete}" fill="${d.peau}" ${trait}/>`;
      if (tq) s += `<ellipse cx="${-p.tete + 4}" cy="${p.teteY + 14}" rx="18" ry="26" fill="${d.peau}" ${trait}/>`;
      else s += `<ellipse cx="${-p.tete}" cy="${p.teteY + 14}" rx="18" ry="26" fill="${d.peau}" ${trait}/><ellipse cx="${p.tete}" cy="${p.teteY + 14}" rx="18" ry="26" fill="${d.peau}" ${trait}/>`;
      s += `<circle cx="0" cy="${p.teteY}" r="${p.tete - T / 2}" fill="${d.peau}"/>`;
      s += `<circle cx="0" cy="${p.teteY}" r="${p.tete - T / 2}" fill="url(#omb)"/>`;
      s += visage(d, p, e) + (tq ? `<g transform="translate(${-p.tete * 0.08} 0)">` + cheveuxAvant(d, p) + `</g>` : cheveuxAvant(d, p)) + `</g>`;
      if (avecBras) s += tq ? brasG(d, p, 1, ad, e, xBD) : brasG(d, p, -1, ag, e) + brasG(d, p, 1, ad, e);
    }
    s += `</g></g>`;
    return s;
  };
})();
