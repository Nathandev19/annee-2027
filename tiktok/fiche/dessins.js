// Dessins communs à toutes les fiches. Repère d'une carte : centre (0, 0), environ 820 x 780.
const ENCRE = '#2a1a3a', CREME = '#fbf3e2', OR = '#e9b44c', BLEU = '#3f7fb8', VIOLET = '#5b3fa8';
let BORD = '#8e1f3b'; // couleur du signe, remplacée au chargement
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
  Verseau: '<path d="M-28 -4 L-16 -16 L-6 -4 L6 -16 L16 -4 L28 -16 M-28 16 L-16 4 L-6 16 L6 4 L16 16 L28 4"/>',
  Gémeaux: '<path d="M-24 -27 Q0 -16 24 -27 M-24 27 Q0 16 24 27 M-10 -21 V21 M10 -21 V21"/>',
  Balance: '<path d="M-27 22 H27 M-27 8 H-11 Q-20 -2 -16 -13 Q-9 -26 0 -26 Q9 -26 16 -13 Q20 -2 11 8 H27"/>',
  Bélier: '<path d="M-26 -8 Q-28 -26 -14 -26 Q0 -24 0 26 Q0 -24 14 -26 Q28 -26 26 -8"/>',
  Sagittaire: '<path d="M-22 24 L24 -24 M2 -24 H24 V-2 M-16 -4 L6 18"/>',
  Cancer: '<circle cx="-13" cy="-9" r="9"/><circle cx="13" cy="9" r="9"/><path d="M-22 -11 Q-4 -30 25 -16 M22 11 Q4 30 -25 16"/>',
  Poissons: '<path d="M-20 -26 Q-2 0 -20 26 M20 -26 Q2 0 20 26 M-20 0 H20"/>',
  Vierge: '<path d="M-26 -18 q7 -6 7 5 V18 M-19 -12 q11 -14 12 3 V18 M-7 -12 q11 -14 12 3 V14 q2 12 14 14 M5 -8 q20 -14 16 6 Q16 14 -2 26"/>',
  Capricorne: '<path d="M-24 -20 q9 0 9 16 v14 v-16 q2 -16 14 -16 q8 2 6 16 v14 q-2 14 -12 16"/><circle cx="14" cy="9" r="9"/>',
  Taureau: '<circle cx="0" cy="9" r="15"/><path d="M-20 -26 Q-14 -6 0 -6 Q14 -6 20 -26"/>',
  Scorpion: '<path d="M-28 -18 q7 -6 7 5 V18 M-21 -12 q11 -14 12 3 V18 M-9 -12 q11 -14 12 3 V14 q2 12 20 8 M15 14 l10 8 l-9 9"/>' };
const glyphe = (n, x, y, e, c) => `<g transform="translate(${x} ${y}) scale(${e})" fill="none" stroke="${c}" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round">${GLYPHES[n]}</g>`;
function decor(t) {
  let s = '<rect width="1080" height="1920" fill="url(#nuit)"/>'; for (let i = 0; i < 90; i++) s += `<circle cx="${alea(i) * 1080}" cy="${alea(i + 99) * 1920}" r="${1.5 + alea(i + 7) * 3}" fill="#ffe9bd" opacity="${.25 + .55 * Math.abs(Math.sin(t * 1.2 + i))}"/>`;
  return s;
}
