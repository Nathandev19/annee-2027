// Dessins communs à toutes les fiches. Repère d'une carte : centre (0, 0), environ 820 x 780.
const ENCRE = '#2a1a3a', CREME = '#fbf3e2', BORD = '#8e1f3b', OR = '#e9b44c', BLEU = '#3f7fb8', VIOLET = '#5b3fa8';
const DEFS = `<defs><radialGradient id="nuit" cx=".5" cy=".35" r=".95"><stop offset="0" stop-color="#43338c"/><stop offset=".6" stop-color="#231854"/><stop offset="1" stop-color="#120b30"/></radialGradient>
<linearGradient id="mer" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6fb4dc"/><stop offset=".45" stop-color="#2d6aa5"/><stop offset="1" stop-color="#0d2148"/></linearGradient>
<filter id="om" x="-10%" y="-10%" width="120%" height="125%"><feDropShadow dx="0" dy="14" stdDeviation="14" flood-color="#0a0520" flood-opacity=".5"/></filter></defs>`;
const TR = `stroke="${ENCRE}" stroke-width="8" stroke-linejoin="round" stroke-linecap="round"`;
const R = (x, y, w, h, r, c, p = TR) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${c}" ${p}/>`;
const C = (x, y, r, c, p = TR) => `<circle cx="${x}" cy="${y}" r="${r}" fill="${c}" ${p}/>`;
const P = (d, c = 'none', p = TR) => `<path d="${d}" fill="${c}" ${p}/>`;
const G = (x, y, k, rot, s) => k <= .001 ? '' : `<g transform="translate(${x} ${y}) rotate(${rot}) scale(${k})">${s}</g>`;
const tx = (s, x, y, t, c = ENCRE, k = '', a = 'middle') => `<text x="${x}" y="${y}" font-size="${t}" fill="${c}" text-anchor="${a}" class="${k}">${s}</text>`;
const alea = (i) => { const x = Math.sin(i * 127.1 + 3.7) * 43758.5453; return x - Math.floor(x); };
const coeur = (x, y, e, c, rot = 0) => G(x, y, e, rot, P('M0 60 C-120 -14 -78 -100 -26 -80 Q-6 -72 0 -50 Q6 -72 26 -80 C78 -100 120 -14 0 60z', c));
const eclats = (r, n, t, c = OR) => Array.from({ length: n }, (_, i) => { const a = i / n * 6.283 + t * .3, r2 = r + 26 + 10 * Math.sin(t * 5 + i); return P(`M${Math.cos(a) * r} ${Math.sin(a) * r} L${Math.cos(a) * r2} ${Math.sin(a) * r2}`, 'none', `stroke="${c}" stroke-width="9" stroke-linecap="round"`); }).join('');
const pastille = (s, x, y, k, c = BORD, ct = '#fff', taille = 52) => { const w = s.length * taille * .6 + 60; return G(x, y, k, 0, R(-w / 2, -taille * .82, w, taille * 1.6, taille * .8, c, '') + tx(s, 0, taille * .33, taille, ct)); };
// Emplacement en attente : la carte n'est jamais vide avant que le mot soit dit.
const attente = (x, y, r, t) => `<circle cx="${x}" cy="${y}" r="${r}" fill="#efe3c8" stroke="#cdbb93" stroke-width="6" stroke-dasharray="22 16" stroke-dashoffset="${t * -40}"/>` + tx('?', x, y + r * .32, r * .95, '#cdbb93', 't');
const GLYPHES = {
  Cancer: '<circle cx="-13" cy="-9" r="9"/><circle cx="13" cy="9" r="9"/><path d="M-22 -11 Q-4 -30 25 -16 M22 11 Q4 30 -25 16"/>',
  Poissons: '<path d="M-20 -26 Q-2 0 -20 26 M20 -26 Q2 0 20 26 M-20 0 H20"/>',
  Vierge: '<path d="M-26 -18 q7 -6 7 5 V18 M-19 -12 q11 -14 12 3 V18 M-7 -12 q11 -14 12 3 V14 q2 12 14 14 M5 -8 q20 -14 16 6 Q16 14 -2 26"/>',
  Capricorne: '<path d="M-24 -20 q9 0 9 16 v14 v-16 q2 -16 14 -16 q8 2 6 16 v14 q-2 14 -12 16"/><circle cx="14" cy="9" r="9"/>',
  Taureau: '<circle cx="0" cy="9" r="15"/><path d="M-20 -26 Q-14 -6 0 -6 Q14 -6 20 -26"/>',
  Scorpion: '<path d="M-28 -18 q7 -6 7 5 V18 M-21 -12 q11 -14 12 3 V18 M-9 -12 q11 -14 12 3 V14 q2 12 20 8 M15 14 l10 8 l-9 9"/>' };
const glyphe = (n, x, y, e, c) => `<g transform="translate(${x} ${y}) scale(${e})" fill="none" stroke="${c}" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round">${GLYPHES[n]}</g>`;
// Petit scorpion, mascotte de la fiche. o : yeux ('ouverts' | 'joie' | 'malin'), regard, pince (0 fermée, 1 levée), dard (balancement)
function scorpion(t, x, y, e, o = {}) {
  const b = Math.sin(t * 3) * 5, l = (o.pince || 0) * -46, q = Math.sin(t * 2.2) * 7, c = o.c || BORD, c2 = '#b8354f', rx = (o.regard || 0) * 9;
  const seg = [[96, -28, 34], [140, -66, 31], [164, -118, 28], [160, -172, 25], [128, -212, 22]].map(([a, d, r], i) => C(a + q * i * .5, d + b * .3, r, i % 2 ? c2 : c)).join('');
  const oeil = (k) => o.yeux === 'joie' ? P(`M${k - 15} -48 q15 -22 30 0`) : C(k, -52, 25, '#fff') + `<circle cx="${k + rx}" cy="-50" r="12" fill="${ENCRE}"/><circle cx="${k + rx + 4}" cy="-55" r="4" fill="#fff"/>` + (o.yeux === 'malin' ? P(`M${k - 27} ${-78 + (k > -50 ? -2 : 12)} L${k + 27} ${-78 + (k > -50 ? 12 : -2)}`, 'none', `stroke="${ENCRE}" stroke-width="11" stroke-linecap="round"`) : '');
  const pince = (s) => `<g transform="translate(${s < 0 ? -178 : 112} ${(s < 0 ? 6 : 44) + l * (s < 0 ? 1 : .5) + b}) scale(${s} 1)">` + P('M-34 26 Q10 34 26 4', 'none', `stroke="${ENCRE}" stroke-width="30" stroke-linecap="round"`) + P('M-34 26 Q10 34 26 4', 'none', `stroke="${c}" stroke-width="15" stroke-linecap="round"`) + P('M8 -6 C-20 -54 20 -92 44 -80 L38 -48 L68 -66 C86 -30 60 10 30 8z', c2) + '</g>';
  return `<g transform="translate(${x} ${y}) scale(${e})">` + [0, 1, 2].map(i => P(`M${-20 + i * 42} 34 q-6 26 ${-16 + i * 6} 40 M${-52 + i * 42} 34 q-8 22 -20 32`)).join('')
    + seg + P(`M${118 + q * 2} -226 q-44 -22 -52 18 q26 -8 44 14z`, OR) + pince(-1)
    + P(`M-132 -14 C-132 -84 34 -92 86 -40 C116 -4 92 48 20 50 L-70 50 C-112 50 -132 26 -132 -14z`, c) + P('M20 -58 q18 48 2 104 M60 -52 q16 44 0 88', 'none', `stroke="${ENCRE}" stroke-width="6" opacity=".45"`)
    + oeil(-84) + oeil(-24) + P(o.yeux === 'malin' ? 'M-72 10 q24 12 40 -8' : 'M-76 4 q22 24 44 0') + `<ellipse cx="-108" cy="0" rx="13" ry="8" fill="#ff8d8d" opacity=".6"/><ellipse cx="4" cy="0" rx="13" ry="8" fill="#ff8d8d" opacity=".6"/>${pince(1)}</g>`;
}
function decor(t) {
  let s = '<rect width="1080" height="1920" fill="url(#nuit)"/>'; for (let i = 0; i < 90; i++) s += `<circle cx="${alea(i) * 1080}" cy="${alea(i + 99) * 1920}" r="${1.5 + alea(i + 7) * 3}" fill="#ffe9bd" opacity="${.25 + .55 * Math.abs(Math.sin(t * 1.2 + i))}"/>`;
  return s;
}
