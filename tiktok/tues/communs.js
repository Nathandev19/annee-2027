// Tout ce qui sert à n'importe quel signe. Chaque signe (lion.js, vierge.js…) remplit SIGNE et RENDUS. Chargé après scenes.js, dont on réutilise les objets.
for (const k in RENDUS) if (!['douze', 'jupiter'].includes(k)) delete RENDUS[k];
for (const k in ACCENT) delete ACCENT[k]; Object.assign(ACCENT, { douze: '#5b2a8f', jupiter: '#a5480f' });
let SIGNE = {};
// Regard, sourcils et bouche communs. c : { e écart des yeux, y, w, iris, sourcil, joue, peau, by bouche, cils }
function traits(t, o, c) {
  const e = o.exp || 'sourire', [rx, ry] = o.regard || [0, 0], X = rx * 12, Y = ry * 8, cligne = (t + (o.dec || .4)) % 3.1 < .1, E0 = c.e, bx = X * .6, by = c.by + Y * .5; let s = '';
  if (o.parle) s += E(bx, by + 8, 25, 5 + 17 * Math.abs(sin(t, 13) * sin(t, 5.3, 1)), '#7a1f33', 7);
  else if (e === 'joie') s += P(`M${bx - 42} ${by - 4} h84 q-6 46 -42 46 t-42 -46z`, '#7a1f33', 7) + `<path d="M${bx - 18} ${by + 31} q18 -18 36 0 q-18 14 -36 0z" fill="#ff7c8d"/>`;
  else if (e === 'surpris') s += E(bx, by + 12, 17, 21, '#7a1f33', 7);
  else if (e === 'fache') s += L(`M${bx - 32} ${by + 16} q32 -26 64 0`, ENCRE, 9);
  else if (e === 'triste') s += L(`M${bx - 24} ${by + 14} q24 -18 48 0`, ENCRE, 9);
  else if (e === 'blase') s += L(`M${bx - 28} ${by + 6} h56`, ENCRE, 9);
  else s += L(`M${bx - 30} ${by} q${e === 'malin' ? 42 : 30} 28 ${e === 'malin' ? 68 : 60} ${e === 'malin' ? -10 : 0}`, ENCRE, 9);
  for (const k of [-1, 1]) {
    const x = k * E0 + X, y = c.y + Y;
    if (e === 'joie' && !o.ouverts) s += L(`M${x - 28} ${y + 8} q28 -40 56 0`, ENCRE, 11);
    else if (e === 'dort' || cligne) s += L(`M${x - 28} ${y} q28 24 56 0`, ENCRE, 11);
    else {
      const g = e === 'surpris' ? 1.18 : 1;
      s += E(x, y, c.w * g, c.w * 1.18 * g, c.blanc || '#fff', 8) + C(x + rx * 10, y + 3 + ry * 11, c.w * .62, c.iris, 0) + C(x + rx * 10, y + 3 + ry * 11, c.w * .34, '#140a10', 0) + C(x + rx * 10 + 7, y - 6 + ry * 11, 7, '#fff', 0);
      if (['blase', 'triste', 'fache'].includes(e)) { const h = e === 'blase' ? 40 : 25, d = e === 'fache' ? k * 9 : 0; s += P(`M${x - c.w - 6} ${y - c.w * 1.18 - 7} h${c.w * 2 + 12} V${y - c.w * 1.18 - 7 + h} h${-c.w * 2 - 12}z`, c.peau, 0) + L(`M${x - c.w - 2} ${y - c.w * 1.18 - 7 + h - d} L${x + c.w + 2} ${y - c.w * 1.18 - 7 + h + d}`, ENCRE, 9); }
      if (c.cils) s += L(`M${x + k * (c.w - 2)} ${y - c.w * .7} l${k * 18} -14 M${x + k * (c.w - 12)} ${y - c.w} l${k * 12} -18`, ENCRE, 8);
    }
    const inc = { fache: k * -20, triste: k * 16, malin: k > 0 ? 8 : -4 }[e] || k * 3, h = c.y - 52 + ({ surpris: -18, joie: -6, malin: k > 0 ? -14 : 4 }[e] || 0);
    s += L(`M${x - 27} ${h + Y - inc * .7} L${x + 27} ${h + Y + inc * .7}`, c.sourcil, c.ep || 14) + E(k * (E0 + 40) + X * .4, c.y + 56, 20, 13, c.joue, 0);
  }
  return s;
}
function brasS(ex, ey, mx, my, pli, manche, main) {
  const S = 128; let dx = mx - ex, dy = my - ey, d = Math.hypot(dx, dy) || 1;
  if (d > 2 * S - 2) { const k = (2 * S - 2) / d; mx = ex + dx * k; my = ey + dy * k; dx = mx - ex; dy = my - ey; d = 2 * S - 2; }
  const h = Math.sqrt(S * S - d * d / 4), cx = ex + dx / 2 + pli * h * -dy / d, cy = ey + dy / 2 + pli * h * dx / d, d1 = `M${ex} ${ey} Q${cx} ${cy} ${mx} ${my}`;
  return L(d1, ENCRE, 70) + L(d1, manche, 52) + main(mx, my, Math.atan2(my - cy, mx - cx) * 180 / Math.PI);
}
// Même repère que le taureau : origine entre les pieds, mains mg / md, sens des coudes pg / pd, o.devant par-dessus tout.
function H(t, o) {
  const S = SIGNE, resp = sin(t, 2.6) * 4, mg = o.mg || [-168, -196], md = o.md || [168, -196];
  const bg = brasS(-106, -318 - resp * .5, mg[0], mg[1], o.pg ?? 1, S.manche, S.main), bd = brasS(106, -318 - resp * .5, md[0], md[1], o.pd ?? -1, S.manche, S.main);
  return `<g transform="translate(${o.x} ${o.y}) rotate(${o.rot || 0}) scale(${o.e || 1})">` + (o.assis || o.rot ? '' : `<ellipse cx="0" cy="4" rx="190" ry="26" fill="${ENCRE}" opacity=".3"/>`) + (o.derriere || '') + S.queue(t, o) + (o.assis ? '' : S.jambes) + S.corps + `<g transform="translate(0 ${-440 - resp}) rotate(${o.teteRot ?? sin(t, 1.7) * 2})">${S.tete(t, o)}</g>` + bg + bd + (o.devant || '') + '</g>';
}
const Tt = (t, o = {}) => SIGNE.tete(t, o), HB = (t, o) => H(t, { x: 540, y: 1660, e: 1.5, ...o });
const CROISES = { mg: [80, -230], md: [-80, -210], pg: -1, pd: 1 }, LEVES = { mg: [-200, -500], md: [200, -500], pg: -1, pd: 1 }, JOUES = { mg: [-104, -372], md: [104, -372], pg: -1, pd: 1 }, CHUT = { md: [14, -342], pd: 1, mg: [-150, -210] };
// Décor courant : [fond, rayons, sol]. Rubrique et grand mot par-dessus. a : instant où le mot tombe.
const D = (t, [c, r, g], s, mot, a = 0, ct = OR, pu = '') => scene(c, r, t, (g ? sol(g) : '') + s + (pu ? puce(pu) : '') + (mot ? titre(mot, t, a, ct, 420, ct === CREME || ct === OR || /^#f/.test(ct) ? ENCRE : CREME) : ''));
const TON = { rouge: ['#d8342a', '#e34a3e', '#8f1d16'], rose: ['#e8476a', '#f0627f', '#a3214a'], orange: ['#ff7a3d', '#ff9055', '#b3441a'], jaune: ['#f4b42f', '#f8c456', '#b8632a'], vert: ['#22965a', '#31a869', '#0f5c3a'], eau: ['#26a4b8', '#3db5c8', '#15707f'], ciel: ['#58c3ea', '#74d0f0', '#3fa35b'], bleu: ['#2f6fd0', '#4180dc', '#1c3f80'], nuit: ['#1c2468', '#26307a', '#10163f'], violet: ['#5b2a8f', '#6c38a3', '#2b1250'], prune: ['#8f2456', '#a13367', '#4d0f2c'], gris: ['#56688f', '#64769d', '#36456b'] };
const objet = (x, y, k, lt, t, s, rot = 3) => G(x, y, k * (.72 + .28 * ap(lt, 0)), sin(t, 2) * rot, s);
const brille = (t, l, c = '#fff') => l.map(([x, y], i) => eclat(x, y, 24 + 46 * Math.abs(sin(t, 3, i)), c)).join('');
const Qs = (t, l, c = CREME) => l.map(([x, y], i) => tx('?', x, y + sin(t, 4, i) * 20, 150, c, 't', TR_(8))).join('');
const texteBulle = (x, y, l, h, s, k, taille, ct = ENCRE, rot = -2, pointe = 60) => bulle(x, y, l, h, s, k, rot, '#fff', ct, taille, pointe);
const telephone = (x, y, k, rot, s, haut = '') => G(x, y, k, rot, R(-330, -470, 660, 940, 80, ENCRE, 12) + R(-294, -434, 588, 868, 54, '#dff3ff', 0) + (haut ? R(-294, -434, 588, 130, 54, '#3e6fb0', 0) + tx(haut, 0, -346, 56, '#fff') : '') + s);
const pouce = (x, y, l, h, s, c, k = 1, ct = ENCRE) => G(x, y, k, 0, R(-l / 2, -h / 2, l, h, 44, c, 8) + tx(s, 0, h * .2, h * .52, ct));
const livre = (x, y, k, rot, c) => G(x, y, k, rot, R(-110, -150, 220, 300, 12, c, 12) + L('M-78 -150 V150', ENCRE, 8) + R(-44, -96, 120, 54, 8, CREME, 7));
const loupe = (x, y, k, rot, s = '') => G(x, y, k, rot, L('M0 150 V330', ENCRE, 60) + L('M0 150 V330', '#a8623a', 38) + C(0, 0, 160, '#dff3ff', 12) + s + `<circle r="146" fill="none" stroke="${OR}" stroke-width="22"/>` + L('M-90 -50 q20 -50 70 -62', '#fff', 14));
const clap = (x, y, k, rot, t) => G(x, y, k, rot, R(-220, -90, 440, 300, 20, '#2c2450', 12) + tx('SCÈNE 1', 0, 90, 84, CREME) + `<g transform="translate(-220 -90) rotate(${-10 - 14 * Math.abs(sin(t, 5))})">` + R(0, -76, 440, 72, 10, CREME, 12) + [0, 1, 2, 3].map(i => P(`M${30 + i * 110} -76 h50 l-30 72 h-50z`, '#2c2450', 0)).join('') + '</g>');
const plante = (x, y, k, t, c) => G(x, y, k, 0, L('M0 0 q20 -120 0 -240', ENCRE, 28) + L('M0 0 q20 -120 0 -240', '#3fa35b', 13) + c);
// Petites icônes des douze signes pour les médaillons.
const ICONES = {
  'Bélier': ['#ff6b57', (t) => P('M-60 -30 C-150 -20 -160 -150 -80 -140 C-40 -130 -50 -80 -76 -86', '#ffe0b0') + P('M60 -30 C150 -20 160 -150 80 -140 C40 -130 50 -80 76 -86', '#ffe0b0') + P('M-62 -70 H62 L40 66 Q0 116 -40 66z', '#fff') + yeux(0, -16, 28, t, 15) + L('M-12 70 q12 10 24 0', ENCRE, 7)],
  Taureau: ['#3fb765', (t) => G(0, 10, .72, 0, tete(t, { sansFleur: 1 }))],
  'Gémeaux': ['#ffc93c', (t) => [-1, 1].map(s => C(s * 58, -20, 62, s < 0 ? '#f6cda8' : '#c98a5e') + P(`M${s * 58 - 64} -30 Q${s * 58 - 60} -96 ${s * 58} -92 Q${s * 58 + 60} -96 ${s * 58 + 64} -30 Q${s * 58} -66 ${s * 58 - 64} -30z`, s < 0 ? '#a8432b' : '#33211c') + yeux(s * 58, -12, 20, t, 10) + L(`M${s * 58 - 14} 18 q14 14 28 0`, ENCRE, 7)).join('')],
  Cancer: ['#ff8a6b', (t) => L('M-90 10 Q-150 -40 -110 -90 M90 10 Q150 -40 110 -90', ENCRE, 26) + [-1, 1].map(c => G(c * 108, -104, 1, c * 14, P('M-34 20 Q-56 -40 -14 -62 L0 -22 L14 -62 Q56 -40 34 20 Q0 40 -34 20z', '#ffd0c0'))).join('') + E(0, 20, 110, 74, '#ffd0c0') + yeux(0, 0, 34, t, 20) + L('M-20 46 q20 16 40 0', ENCRE, 8)],
  Vierge: ['#f2c14e', () => L('M0 100 V-120', ENCRE, 20) + [0, 1, 2, 3].map(i => E(-34, -90 + i * 40, 18, 34, OR, 8) + E(34, -90 + i * 40, 18, 34, OR, 8)).join('') + E(0, -136, 18, 36, OR, 8)],
  Balance: ['#ff8fb5', (t) => G(0, 0, 1, sin(t, 2) * 6, L('M0 90 V-120 M-110 -100 H110', ENCRE, 20) + L('M-110 -100 L-150 0 H-70z M110 -100 L150 0 H70z', ENCRE, 8) + P('M-158 0 H-62 Q-70 50 -110 50 Q-150 50 -158 0z', OR) + P('M62 0 H158 Q150 50 110 50 Q70 50 62 0z', OR) + C(0, -124, 20, OR)) + P('M-60 100 Q0 60 60 100z', OR)],
  Scorpion: ['#7d2457', (t) => G(0, 40, .5, 0, scorpion(t, 0, 0, 1, {}))],
  Sagittaire: ['#8a6fd0', () => G(0, -10, 1, 45, L('M0 120 V-110', ENCRE, 26) + L('M0 120 V-110', '#e0a02f', 12) + P('M-40 -90 L0 -160 L40 -90z', CREME) + P('M-34 130 L0 90 L34 130 V80 L0 44 L-34 80z', '#ff6b57')) + `<path d="M-110 -70 Q-20 110 120 50" fill="none" stroke="${ENCRE}" stroke-width="22" stroke-linecap="round"/>`],
  Capricorne: ['#8f93a8', (t) => P('M-70 -40 Q-140 -140 -40 -170 Q-70 -110 -20 -60z', CREME) + P('M70 -40 Q140 -140 40 -170 Q70 -110 20 -60z', CREME) + P('M-70 -60 H70 L44 70 Q0 130 -44 70z', '#c9c4d8') + yeux(0, -20, 30, t, 15) + P('M-16 96 L0 130 L16 96z', CREME, 7)],
  Verseau: ['#3f5fe0', (t) => G(-10, -50, 1, -28, P('M-46 -60 H46 L36 -36 Q84 20 30 70 H-30 Q-84 20 -36 -36z', CREME)) + [0, 1].map(i => L(`M-96 ${62 + i * 34} q24 -26 48 0 t48 0 t48 0 t48 0`, '#9fe0f0', 14)).join('')],
  Lion: ['#8f1638', (t) => G(0, 0, .6, 0, lion(t, 0, 0, 1, {}))],
  Poissons: ['#3fb7d8', () => poisson(0, -60, .9, -8, '#ffd75e') + `<g transform="scale(-1 1)">${poisson(0, 50, .9, 8, '#ff9ac2')}</g>`],
};
const communs = {
  ouv: (ac, o) => (t, lt) => affiche2(t, lt, { exp: 'malin', regard: [sin(t, 1.4) * .5, 0], mg: [-214, -240], md: [214, -240], ...o }),
  dates: (j1, m1, j2, m2, motB, ton) => (t, lt, T) => { const b = T(motB) - .5, k = ap(t, b); return scene(ton[0], ton[1], t, sol(ton[2], 1300) + H(t, { x: 540, y: 1270, e: 1.06, exp: 'joie', ouverts: 1, regard: [k > .5 ? 1 : -1, -.3], mg: [-150, -330], md: [150, -330] }) + calendrier(258, 1210, .6 + .55 * ap(lt, -.2), -6, m1.toUpperCase(), j1, '#1f8a5a') + calendrier(822, 1210, 1.15 * k, 6, m2.toUpperCase(), j2, '#e8553f') + titre(`${j1} ${m1}`, t, 0, CREME, 300, ENCRE, 140) + titre(`${j2} ${m2}`, t, b, OR, 450, ENCRE, 140)); },
  jour: (ab, n, mot, ton, coul) => (t, lt, T) => scene(ton[0], ton[1], t, Array.from({ length: 26 }, (_, i) => G(alea(i) * 1080, (alea(i + 50) * 1900 + t * 300) % 1900, 1, t * 200 + i * 40, R(-14, -8, 28, 16, 3, [OR, '#3fb7b0', '#fff', '#e0314f'][i % 4], 5))).join('') + G(540, 960, .8 + .2 * ap(lt, 0), sin(t, 3) * 2, R(-350, -330, 700, 740, 46, CREME, 12) + P('M-350 -150 V-284 Q-350 -330 -304 -330 H304 Q350 -330 350 -284 V-150z', coul, 12) + [-200, 0, 200].map(a => R(a - 20, -380, 40, 110, 20, '#d9dbe8')).join('') + ['L', 'M', 'M', 'J', 'V', 'S', 'D'].map((j, i) => tx(j, -270 + i * 90, -186, 62, i === n ? OR : '#fff')).join('') + tx(ab, 0, 130, ab[0] === 'M' ? 222 : 270, coul, 't', TR_(10)) + yeux(0, 246, 90, t, 32, [0, 0]) + L('M-60 300 q60 60 120 0', ENCRE, 12)) + puce('Ton jour') + titre(mot, t, T(mot) - .1, OR)),
  chiffre: (n, mot, tour, ton) => (t, lt, T) => scene(ton[0], ton[1], t, sol(ton[2]) + G(540, 1330, .7 + .3 * ap(lt, 0), sin(t, 2) * 3, tx(n, 0, 40, 980, ENCRE, 't', TR_(56)) + tx(n, 0, 40, 980, OR, 't')) + H(t, { x: 870, y: 1400, e: .62, exp: 'joie', ...LEVES }) + [0, 1, 2, 3, 4, 5].map(i => { const a = i * Math.PI / 3 + t * .7; return tour(540 + Math.cos(a) * 430, 980 + Math.sin(a) * 400, .55 * ap(lt, i * .07), t * 40); }).join('') + puce('Ton chiffre') + titre(mot, t, T(mot) - .1, CREME)),
  // La couleur du signe monte comme de la peinture. cle : mot qui la déclenche.
  pot: (mot, cle, c, fd, motif, ct = c) => (t, lt, T) => { const k = ease((t - T(cle) + .25) / .8); return fond(fd[0]) + rayons(t, fd[1]) + `<g transform="translate(0 ${-1250 * k})">` + P(`M-140 1980 Q0 ${1880 + sin(t, 5) * 30} 160 1960 T460 1960 T760 1960 T1060 1960 T1260 1960 V3900 H-140z`, c, 14) + '</g>' + G(720, 920, 1.1, -28 + sin(t, 2) * 3, L('M-170 -150 Q0 -330 170 -150', ENCRE, 16) + P('M-190 -150 L-150 200 H150 L190 -150z', '#8b93ad', 12) + E(0, -150, 190, 50, c, 12) + P('M-188 -150 Q-170 0 -130 -60 Q-100 60 -50 -40 Q0 -90 0 -104z', c, 9) + R(-110, -10, 220, 130, 16, CREME, 8) + motif) + puce('Ta couleur') + titre(mot, t, T(cle) - .15, ct, 420, ct === CREME ? ENCRE : CREME) + VIG; },
  installe: () => (t, lt) => D(t, ['#ff9f43', '#ffb45f', '#2f9e5b'], maison(690, 1360, 2.05, CREME, SIGNE.toit) + jupiter(t, 50 + ease(lt / .7) * 210, 1060 - Math.abs(sin(t, 9)) * 26, 190, { regard: [1, 0] }) + R(240, 1230, 230, 160, 20, '#7a4220') + R(240, 1290, 230, 24, 0, OR, 7) + SIGNE.symbole(690, 800, .55), 'Chez toi', 0, CREME),
  annees: (a, b) => (t, lt, T) => D(t, ['#2a7f8f', '#35909f'], L('M-60 560 Q540 680 1140 540', ENCRE, 12) + [[a, '#ff8fb5', 290, 940, -7, 'malin'], [b, OR, 790, 1080, 6, 'joie']].map(([y, c, x, yy, r, e], i) => G(x, yy, ap(t, T(y) - .12) * 1.25, r + sin(t, 2, i) * 2, R(-200, -190, 400, 390, 14, '#fff', 12) + R(-168, -158, 336, 232, 6, c, 8) + `<clipPath id="ph${i}"><rect x="-162" y="-152" width="324" height="220"/></clipPath><g clip-path="url(#ph${i})">${G(0, 20, .52, 0, Tt(t, { exp: e, dec: i }))}</g>` + tx(y, 0, 168, 100, ENCRE, 't'))).join(''), 'Tu te souviens ?', 0, OR, 'Jupiter était chez toi'),
  lune: (mois, j, mot, ta) => (t, lt, T) => D(t, ['#1b2a78', '#22338a'], etoiles(t, 30, 1700) + G(540, 980, .85 + .15 * ap(lt, 0), sin(t, 2) * 2, R(-330, -360, 660, 760, 50, CREME, 14) + P('M-330 -170 V-310 Q-330 -360 -280 -360 H280 Q330 -360 330 -310 V-170z', '#5f7bf0', 14) + [-190, 190].map(a => R(a - 20, -410, 40, 120, 20, '#d9dbe8')).join('') + tx(mois, 0, -222, 96, '#fff') + tx(j, 0, 260, 440, ENCRE, 't')) + G(880, 1290, ap(t, T('2027') - .15), 10, C(0, 0, 136, OR, 12) + tx('2027', 0, 32, 92, ENCRE, 't')), mot, T(ta) - .1, OR, 'À noter'),
  pleine: () => (t, lt) => D(t, ['#131a55', '#18216a'], etoiles(t, 40, 1300) + lune(540, 850, 390) + P('M-140 1390 Q300 1120 620 1210 T1220 1330 V2100 H-140z', '#0c1038', 12) + H(t, { x: 520, y: 1250, e: .74, exp: 'joie', ...LEVES }), 'Pleine lune', 0, '#fff1c2'),
  phrase: (ton) => (t, lt) => D(t, ton, bulle(540, 960, 820, 560, ['«    »'], .7 + .3 * ap(lt, 0), sin(t, 3) * 2, '#fff', ton[2], 340, -100), 'Tu la dis souvent', 0, OR, 'Ta phrase préférée'),
  trois: (mot2, ton = TON.rouge) => (t, lt) => scene(ton[0], ton[1], t, sol(ton[2]) + G(540, 1370, 1, 0, R(-360, -240, 690, 260, 40, CREME, 14) + R(330, -160, 50, 100, 14, CREME, 14) + R(-326, -206, 90 + 20 * sin(t, 10), 192, 20, '#ff5d4a', 8)) + H(t, { x: 540, y: 1290, e: .9, exp: 'blase', assis: 1, mg: [-200, -120], md: [200, -120], teteRot: 10 }) + titre('3 choses', t, 0, OR, 380) + titre(mot2, t, .5, CREME, 530, ENCRE, 110)),
  colle: (S) => (t, lt, T) => { const q = S.map(m => T(m) - .1); return D(t, ['#e0315f', '#ea4b75'], C(540, 955, 130, 'url(#halo)', 0) + S.map((m, i) => medaillon(i % 2 ? 798 : 282, i < 2 ? 690 : 1180, 1.08 * ap(t, q[i]), ICONES[m][0], m.toUpperCase(), ICONES[m][1](t))).join('') + coeur(540, 960, .78 + .1 * sin(t, 7), '#fff') + (t < q[0] ? G(540, 1010, 1.4 * ap(lt, 0), 0, Tt(t, { exp: 'joie' })) : ''), 'Ça colle', T('colle') - .2, OR, 'En amour'); },
  stars: (ton) => (t, lt) => D(t, ton, etoiles(t, 40, 1500) + G(540, 1000, 1.15 * (.7 + .3 * ap(lt, 0)), sin(t, 2) * 5, P('M0 -400 L104 -140 L380 -120 L166 60 L236 330 L0 184 L-236 330 L-166 60 L-380 -120 L-104 -140z', OR, 18) + SIGNE.symbole(0, 20, 1, '#fff')), 'Ton signe', 0, CREME),
  cadeau: () => (t, lt, T) => affiche2(t, lt, { exp: 'joie', ouverts: 1, mg: [-120, -300], md: [120, -300] }, paquet(t, lt, T('offert') - .2)),
  fin: () => (t, lt, T) => affiche2(t, lt + 1, { exp: 'joie', mg: [-240, -420], pg: -1, md: [214, -240] }, G(540, 1372, .9 + .1 * sin(t, 7), 0, R(-400, -84, 800, 168, 84, '#fff', 12) + tx('Lien en bio', -60, 32, 92, ENCRE) + C(306, 0, 62, '#e0314f', 9) + P('M284 10 L306 -28 L328 10 M306 -24 V32', 'none', 10).replace(ENCRE, '#fff'))),
};
// Cadeau : le carton affiche la même promesse que le site.
function paquet(t, lt, a) { const k = ap(lt + .3, 0), o = ap(t, a); return G(540, 1290, k * .74, sin(t, 3) * 2, R(-230, -120, 460, 250, 18, '#e0314f', 14) + R(-40, -120, 80, 250, 0, OR, 9) + P('M0 -130 C-150 -270 -190 -120 0 -130z M0 -130 C150 -270 190 -120 0 -130z', OR, 10) + R(-256, -150, 512, 70, 14, '#ff5d7a', 12)) + G(540, 1385, o, -2, R(-420, -66, 840, 132, 40, CREME, 12) + tx('Ton mois de l’amour 2027', 0, 22, 62, '#c22f52')); }
function affiche2(t, lt, o, haut = '') {
  const A = SIGNE.affiche, or = `<linearGradient id="or" x1="0" y1="0" x2="0" y2="1"><stop offset=".1" stop-color="#fff6c9"/><stop offset=".5" stop-color="#ffc93c"/><stop offset=".52" stop-color="#f08c1d"/><stop offset="1" stop-color="#ffd75e"/></linearGradient>`;
  return or + fond(A.c) + rayons(t, A.r, 540, 880, 22) + A.derriere(t) + H(t, { x: 540, y: 1750, e: 1.42, ...o }) + A.devant(t)
    + L('M130 196 H330 M750 196 H950', OR, 8) + tx('TU ES', 540, 226, 92, CREME, 't', 'letter-spacing="10"') + (() => { const h = A.h, k = 1 + .05 * (1 - ease(lt / .3)), at = `textLength="${A.l}" lengthAdjust="spacingAndGlyphs"`; return G(540, 412, k, 0, tx(A.nom, 8, 14, h, ENCRE, 't', `${at} ${TR_(28)}`) + tx(A.nom, 0, 0, h, 'url(#or)', 't', at)); })() + haut + VIG;
}
// Petit Verseau cheveux bleus, qui regarde ailleurs (le). Origine entre les pieds, environ 440 de haut.
const verseau = (t, x, y, k) => G(x, y, k, 0, R(-44, -80, 36, 84, 12, '#2c2450', 8) + R(8, -80, 36, 84, 12, '#2c2450', 8) + P('M-70 -66 L-58 -214 Q0 -246 58 -214 L70 -66z', '#3fb7d8', 9) + L('M-46 -130 q16 -18 32 0 t32 0 t32 0', '#fff', 9) + L('M50 -190 L96 -120 L120 -170', ENCRE, 40) + L('M50 -190 L96 -120 L120 -170', '#3fb7d8', 24) + R(100, -240, 46, 80, 10, ENCRE, 7) + C(0, -300, 70, '#f6cda8', 9) + P('M-76 -296 Q-92 -400 0 -396 Q96 -396 76 -296 Q56 -346 20 -340 Q-30 -336 -76 -296z', '#3f5fe0', 9) + yeux(8, -296, 28, t, 15, [1, -.4]) + L('M-4 -258 q14 8 30 -2', ENCRE, 7));
const couronne = (x, y, k, rot = 0) => G(x, y, k, rot, P('M-130 50 L-150 -80 L-70 -20 L0 -120 L70 -20 L150 -80 L130 50z', OR, 12) + [-150, 0, 150].map((a, i) => C(a, i === 1 ? -126 : -88, 17, '#e0314f', 7)).join('') + R(-130, 30, 260, 40, 10, '#f08c1d', 9));

// Personnages repris par plusieurs signes.
const mercure = (t, x, y, r, o = {}) => planete(x, y, r, '#c9ccdc', [[-.6, .2, '#a8adc4'], [-.1, .2, '#e6e8f2'], [.4, .2, '#a8adc4']], t) + [-1, 1].map(s => `<g transform="translate(${x + s * r * .86} ${y - r * .5}) scale(${s * r / 200} ${r / 200}) rotate(${sin(t, 8) * 8})">` + P('M0 0 Q60 -130 190 -130 Q170 -90 130 -80 Q170 -50 110 -30 Q120 0 50 10z', '#fff', 10) + '</g>').join('') + yeux(x, y - r * .1, r * .32, t, r * .14, o.regard) + L(`M${x - r * .2} ${y + r * .24} q${r * .2} ${r * .22} ${r * .4} 0`, ENCRE, 12);
const sagittaire = (t, x, y, k) => G(x, y, k, 0, gens(0, 0, 1.5, '#8a6fd0', '#f6cda8', '#e0912f', { bouche: 'o' }) + G(70, -330, .9, 20, L('M0 90 V-90', ENCRE, 20) + L('M0 90 V-90', '#e0a02f', 9) + P('M-26 -70 L0 -124 L26 -70z', CREME, 7)));
const belier = (t, x, y, k, o = {}) => G(x, y, k, 0, C(0, -40, 130, '#fff') + Array.from({ length: 10 }, (_, i) => C(Math.cos(i * .628) * 118, -60 + Math.sin(i * .628) * 104, 50, '#fff')).join('') + C(0, -40, 118, '#fff', 0) + [-1, 1].map(s => `<g transform="scale(${s} 1)">` + L('M70 -110 C190 -170 240 -20 150 0 C90 10 90 -60 140 -60', ENCRE, 62) + L('M70 -110 C190 -170 240 -20 150 0 C90 10 90 -60 140 -60', '#e0a02f', 40) + '</g>').join('') + P('M-84 -90 H84 L60 90 Q0 140 -60 90z', '#8a5a3c') + yeux(0, -30, 40, t, 24, o.regard) + L('M-70 -84 L-18 -66 M70 -84 L18 -66', ENCRE, 12) + (o.parle ? E(0, 70, 22, 6 + 14 * Math.abs(sin(t, 13)), '#7a1f33', 7) : L('M-24 66 q24 18 48 0', ENCRE, 9)));
// Bouc en costume gris, tête de chèvre : le Capricorne. Origine entre les pieds, environ 470 de haut.
const bouc = (t, x, y, k, o = {}) => G(x, y, k, 0, R(-52, -84, 42, 88, 12, '#2c2450', 8) + R(10, -84, 42, 88, 12, '#2c2450', 8) + P('M-78 -66 L-64 -240 Q0 -270 64 -240 L78 -66z', '#6a7288', 9) + P('M-18 -254 L0 -130 L18 -254z', '#fff', 7) + P('M-9 -246 H9 L12 -160 L0 -140 L-12 -160z', '#e0314f', 6) + P('M-40 -380 Q-110 -470 -20 -500 Q-50 -440 -8 -400z', CREME, 9) + P('M40 -380 Q110 -470 20 -500 Q50 -440 8 -400z', CREME, 9) + P('M-62 -390 H62 L40 -270 Q0 -224 -40 -270z', '#c9c4d8', 9) + yeux(0, -344, 27, t, 15, o.regard) + P('M-14 -252 L0 -206 L14 -252z', CREME, 7) + L(o.triste ? 'M-16 -276 q16 -12 32 0' : 'M-16 -282 h32', ENCRE, 7));
