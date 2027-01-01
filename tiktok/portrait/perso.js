// Personnages en papier découpé, dessinés en SVG. Origine : entre les pieds, y vers le haut négatif. Hauteur debout : environ 640.
const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const mix = (a, b, k) => a + (b - a) * k;
const ease = (x) => 1 - Math.pow(1 - cl(x), 3);
const doux = (x) => { x = cl(x); return x * x * (3 - 2 * x); };
// Ressort : dépasse un peu puis se pose, pour tout ce qui « apparaît ».
const saute = (x) => x <= 0 ? 0 : 1 - Math.exp(-7 * x) * Math.cos(11 * x);
const PEAU = { clair: ['#f6cda8', '#e9ae86'], mat: ['#c98a5e', '#ad6f47'] };
const LOOKS = {
  // Les deux Gémeaux : même tête, même coupe en miroir, seuls la couleur et les lunettes changent.
  bavard: { peau: 'mat', cheveux: '#33211c', haut: '#f2b430', haut2: '#d8921a', bas: '#2f3b6b', chaussure: '#fff4dc', motif: 'rayures', coupe: 'boucles', sens: 1 },
  reveur: { peau: 'mat', cheveux: '#33211c', haut: '#5f7bf0', haut2: '#4159c9', bas: '#2a2148', chaussure: '#ffd98a', motif: 'etoiles', coupe: 'boucles', sens: -1, lunettes: 1 },
  toi: { peau: 'clair', cheveux: '#a8432b', haut: '#ef6a5b', haut2: '#cf4a40', bas: '#6d2f5e', chaussure: '#fff4dc', motif: 'col', coupe: 'carre', sens: 1 },
  fade: { peau: 'clair', cheveux: '#5d606b', haut: '#a9acb6', haut2: '#8d909b', bas: '#6c6f7a', chaussure: '#d7d9de', motif: 'cravate', coupe: 'plat', sens: 1 },
};
// Bras à deux segments : on donne la position de la main, le coude se place tout seul.
function bras(ex, ey, mx, my, pli, coul, ombre, peau, main = 1) {
  const L = 118; let dx = mx - ex, dy = my - ey, d = Math.hypot(dx, dy);
  if (d > 2 * L - 2) { const k = (2 * L - 2) / d; mx = ex + dx * k; my = ey + dy * k; dx = mx - ex; dy = my - ey; d = 2 * L - 2; }
  const h = Math.sqrt(Math.max(0, L * L - d * d / 4)), cx = ex + dx / 2 + pli * h * -dy / (d || 1), cy = ey + dy / 2 + pli * h * dx / (d || 1);
  const px = mx - (mx - cx) * 0.16, py = my - (my - cy) * 0.16;
  return `<path d="M${ex} ${ey} Q${cx} ${cy} ${px} ${py}" fill="none" stroke="${ombre}" stroke-width="50" stroke-linecap="round"/>
  <path d="M${ex} ${ey} Q${cx} ${cy} ${px} ${py}" fill="none" stroke="${coul}" stroke-width="42" stroke-linecap="round"/>
  ${main ? `<circle cx="${mx}" cy="${my}" r="25" fill="${peau}"/>` : ''}`;
}
function visage(l, o, t) {
  const e = o.exp || 'sourire', [rx, ry] = o.regard || [0, 0], X = rx * 13, Y = ry * 9; let s = '';
  const cligne = ((t + 1 + (o.dec || 0)) % 3.3) < 0.11;
  const arc = (x, h, y = -522) => `<path d="M${x - 21} ${y} q21 ${h} 42 0" fill="none" stroke="#2a1a20" stroke-width="9" stroke-linecap="round"/>`;
  for (const c of [-1, 1]) {
    const x = c * 43 + X;
    if (e === 'joie') s += arc(x, -30, -512 + Y);
    else if (e === 'ferme' || cligne) s += arc(x, 20, -524 + Y);
    else {
      const g = e === 'surpris' ? 1.18 : 1;
      s += `<ellipse cx="${x}" cy="${-522 + Y}" rx="${23 * g}" ry="${28 * g}" fill="#fff"/><ellipse cx="${x + rx * 9}" cy="${-520 + Y + ry * 9}" rx="14" ry="17" fill="#2a1a20"/><circle cx="${x + rx * 9 + 5}" cy="${-527 + Y + ry * 9}" r="5.5" fill="#fff"/>`;
      if (e === 'blase' || e === 'triste') s += `<path d="M${x - 27} ${-552 + Y} h54 v${e === 'blase' ? 30 : 20} h-54z" fill="${PEAU[l.peau][0]}"/><path d="M${x - 24} ${-522 + Y - (e === 'blase' ? 0 : 10)} h48" stroke="#2a1a20" stroke-width="7" stroke-linecap="round"/>`;
    }
    const by = { surpris: -578, joie: -566, blase: -562, triste: -566, malin: c > 0 ? -580 : -562 }[e] || -567, inc = { triste: 9 * c, blase: 0, malin: -3 }[e] ?? c * 3;
    s += `<path d="M${x - 20} ${by + Y - inc} L${x + 20} ${by + Y + inc}" stroke="${l.cheveux}" stroke-width="10" stroke-linecap="round"/>`;
    s += `<ellipse cx="${c * 70 + X * .8}" cy="${-482 + Y}" rx="17" ry="11" fill="#f0705f" opacity=".38"/>`;
    if (l.lunettes) s += `<circle cx="${x}" cy="${-522 + Y}" r="36" fill="#fff" fill-opacity=".12" stroke="#ffd98a" stroke-width="7"/>`;
  }
  if (l.lunettes) s += `<path d="M${X - 8} ${-524 + Y} h16" stroke="#ffd98a" stroke-width="7"/>`;
  s += `<path d="M${X * 1.3 - 5} ${-497 + Y} q8 9 14 0" fill="none" stroke="${PEAU[l.peau][1]}" stroke-width="7" stroke-linecap="round"/>`;
  const mx = X * 1.1, my = -470 + Y;
  if (o.parle) { const k = 6 + 17 * Math.abs(Math.sin(t * 13 + (o.dec || 0)) * Math.sin(t * 5.3 + 1)); s += `<ellipse cx="${mx}" cy="${my + 4}" rx="24" ry="${k}" fill="#6b1f2b"/><ellipse cx="${mx}" cy="${my + 4 + k * .5}" rx="14" ry="${k * .4}" fill="#f0705f"/>`; }
  else if (e === 'joie') s += `<path d="M${mx - 31} ${my - 8} h62 q-4 38 -31 38 t-31 -38z" fill="#6b1f2b"/><path d="M${mx - 26} ${my - 8} h52 l-3 9 h-46z" fill="#fff"/>`;
  else if (e === 'surpris') s += `<ellipse cx="${mx}" cy="${my + 6}" rx="13" ry="17" fill="#6b1f2b"/>`;
  else if (e === 'blase') s += `<path d="M${mx - 18} ${my + 3} h36" stroke="#6b1f2b" stroke-width="8" stroke-linecap="round"/>`;
  else if (e === 'triste') s += `<path d="M${mx - 18} ${my + 9} q18 -14 36 0" fill="none" stroke="#6b1f2b" stroke-width="8" stroke-linecap="round"/>`;
  else if (e === 'malin') s += `<path d="M${mx - 20} ${my + 2} q22 18 44 -8" fill="none" stroke="#6b1f2b" stroke-width="8" stroke-linecap="round"/>`;
  else s += `<path d="M${mx - 22} ${my} q22 20 44 0" fill="none" stroke="#6b1f2b" stroke-width="8" stroke-linecap="round"/>`;
  return s;
}
function cheveux(l, avant) {
  const c = l.cheveux, s = l.sens;
  if (l.coupe === 'boucles') {
    const pts = avant ? [[-78, -598, 34], [-38, -622, 40], [12, -628, 42], [58, -610, 38], [88, -580, 28], [-98, -566, 26], [30, -594, 26]] : [[-92, -560, 44], [92, -560, 44], [0, -606, 74], [-60, -600, 54], [60, -600, 54], [-104, -520, 28], [104, -520, 28]];
    return `<g fill="${c}">` + pts.map(([x, y, r]) => `<circle cx="${x * s}" cy="${y}" r="${r}"/>`).join('') + '</g>' + (avant ? `<path d="M${-50 * s} -628 q${20 * s} -20 ${44 * s} -10 M${20 * s} -640 q${24 * s} -8 ${36 * s} 10" stroke="#5a3a30" stroke-width="7" fill="none" stroke-linecap="round"/>` : '');
  }
  if (l.coupe === 'carre') return avant ? `<path d="M-112 -520 C-120 -640 -50 -668 6 -664 C80 -662 124 -610 112 -520 C104 -560 92 -580 60 -586 C10 -574 -50 -580 -78 -596 C-98 -580 -106 -556 -112 -520z" fill="${c}"/><path d="M-40 -640 q40 -16 84 2" stroke="#d0664a" stroke-width="8" fill="none" stroke-linecap="round"/>` : `<path d="M-126 -430 C-146 -560 -120 -672 4 -672 C126 -672 146 -560 126 -430 C124 -404 84 -404 80 -424 L-80 -424 C-84 -404 -124 -404 -126 -430z" fill="${c}"/>`;
  return avant ? `<path d="M-108 -540 C-110 -640 -40 -650 10 -648 C80 -646 112 -610 108 -540 C90 -586 40 -596 -20 -592 C-70 -590 -96 -576 -108 -540z" fill="${c}"/>` : '';
}
let N = 0;
// o : x, y, e (échelle), look, exp, regard, parle, md/mg (mains droite/gauche à l'écran), pd/pg (sens du coude), assis, rot, tete (inclinaison), dec (décalage), saut
function perso(t, o) {
  const l = LOOKS[o.look], [p, p2] = PEAU[l.peau], id = 'p' + N++, dec = o.dec || 0, r = Math.sin(t * 2.6 + dec) * 4;
  const mg = o.mg || [-104, -190 + r], md = o.md || [104, -190 - r], E = o.e || 1;
  const torse = 'M-62 -418 Q0 -436 62 -418 Q98 -408 100 -360 L104 -190 Q104 -164 78 -164 L-78 -164 Q-104 -164 -104 -190 L-100 -360 Q-98 -408 -62 -418z';
  let motif = '';
  if (l.motif === 'rayures') motif = [-372, -322, -272, -222].map(y => `<rect x="-120" y="${y}" width="240" height="22" fill="#fff4dc" opacity=".85"/>`).join('');
  if (l.motif === 'rayuresA') motif = [-372, -322, -272, -222].map(y => `<rect x="-120" y="${y}" width="240" height="22" fill="#5f7bf0" opacity=".75"/>`).join('');
  if (l.motif === 'etoiles') motif = [[-60, -350], [10, -300], [62, -360], [-30, -230], [66, -240], [-78, -280]].map(([x, y]) => `<path d="M${x} ${y - 14} l4 10 10 4 -10 4 -4 10 -4 -10 -10 -4 10 -4z" fill="#ffe3a0"/>`).join('');
  if (l.motif === 'col') motif = `<path d="M-46 -424 Q0 -372 46 -424 L58 -404 Q0 -336 -58 -404z" fill="#fff4dc"/><path d="M-110 -200 h220 v40 h-220z" fill="${l.haut2}"/>`;
  if (l.motif === 'cravate') motif = `<path d="M-40 -424 L0 -388 L40 -424z" fill="#eceef2"/><path d="M-10 -396 h20 l8 90 -18 22 -18 -22z" fill="#6c6f7a"/>`;
  const jambe = (c) => o.assis
    ? `<path d="M${c * 42} -190 Q${c * 60} -150 ${c * 62} -96 L${c * 62} -26" fill="none" stroke="${l.bas}" stroke-width="58" stroke-linecap="round" stroke-linejoin="round"/><path d="M${c * 62 - 32} 0 q0 -34 32 -34 t36 34z" fill="${l.chaussure}"/>`
    : `<path d="M${c * 44} -190 Q${c * (48 + (o.ecart || 0) * .4)} -100 ${c * (48 + (o.ecart || 0))} -24" fill="none" stroke="${l.bas}" stroke-width="54" stroke-linecap="round"/><path d="M${c * (48 + (o.ecart || 0)) - 31} 0 q0 -36 31 -36 t${c > 0 ? 40 : 33} 36z" fill="${l.chaussure}"/>`;
  const devant = o.devant || '';
  return `<g transform="translate(${o.x} ${o.y - (o.saut || 0)}) scale(${E * (o.miroir ? -1 : 1)} ${E}) rotate(${o.rot || 0})">
  ${o.ombre === 0 ? '' : `<ellipse cx="0" cy="${4 + (o.saut || 0) / E}" rx="${120 - cl((o.saut || 0) / 8, 0, 50)}" ry="16" fill="#120a26" opacity=".3"/>`}
  ${o.sansJambes ? '' : jambe(-1) + jambe(1)}
  <g transform="translate(0 ${r * .6})">
  <g transform="rotate(${(o.tete || 0) + Math.sin(t * 1.7 + dec) * 1.5} 0 -430)">${cheveux(l, 0)}</g>
  <clipPath id="${id}"><path d="${torse}"/></clipPath><path d="${torse}" fill="${l.haut}"/><g clip-path="url(#${id})">${motif}<path d="M46 -440 L130 -440 L130 -150 L72 -150 Q92 -300 46 -440z" fill="${l.haut2}" opacity=".45"/></g>
  <path d="M-28 -450 h56 v30 q-28 26 -56 0z" fill="${p2}"/>
  <g transform="rotate(${(o.tete || 0) + Math.sin(t * 1.7 + dec) * 1.5} 0 -430)">
  <circle cx="-108" cy="-508" r="20" fill="${p2}"/><circle cx="108" cy="-508" r="20" fill="${p2}"/>
  <path d="M-108 -530 C-108 -622 108 -622 108 -530 C108 -450 62 -420 0 -420 C-62 -420 -108 -450 -108 -530z" fill="${p}"/>
  ${visage(l, o, t)}${cheveux(l, 1)}</g>${devant}
  ${bras(-84, -378, mg[0], mg[1], o.pg ?? 1, l.haut, l.haut2, p)}${bras(84, -378, md[0], md[1], o.pd ?? -1, l.haut, l.haut2, p)}
  </g></g>`;
}
