// Dessin d'affiche : traits d'encre épais, aplats vifs, rayons. Tout est en SVG, recalculé à chaque image.
const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), mix = (a, b, k) => a + (b - a) * k;
const ease = (x) => 1 - Math.pow(1 - cl(x), 3), doux = (x) => { x = cl(x); return x * x * (3 - 2 * x); };
const saute = (x) => x <= 0 ? 0 : 1 - Math.exp(-7 * x) * Math.cos(11 * x);
const ap = (t, a, v = 1.9) => saute((t - a) * v);
const ENCRE = '#1b1020', CREME = '#fff6e2', OR = '#ffc93c';
const alea = (i) => { const x = Math.sin(i * 127.1 + 3.7) * 43758.5453; return x - Math.floor(x); };
const sin = (t, v = 1, d = 0) => Math.sin(t * v + d);
const TR_ = (w, c = ENCRE) => w ? `stroke="${c}" stroke-width="${w}" stroke-linejoin="round" stroke-linecap="round"` : '';
const P = (d, f = 'none', w = 10) => `<path d="${d}" fill="${f}" ${TR_(w)}/>`;
const L = (d, c = ENCRE, w = 10) => `<path d="${d}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linejoin="round" stroke-linecap="round"/>`;
const C = (x, y, r, f, w = 10) => `<circle cx="${x}" cy="${y}" r="${Math.max(0, r)}" fill="${f}" ${TR_(w)}/>`;
const E = (x, y, a, b, f, w = 10) => `<ellipse cx="${x}" cy="${y}" rx="${Math.max(0, a)}" ry="${Math.max(0, b)}" fill="${f}" ${TR_(w)}/>`;
const R = (x, y, l, h, r, f, w = 10) => `<rect x="${x}" y="${y}" width="${Math.max(0, l)}" height="${Math.max(0, h)}" rx="${r}" fill="${f}" ${TR_(w)}/>`;
const G = (x, y, k, rot, s, op = 1) => k <= .001 ? '' : `<g transform="translate(${x} ${y}) rotate(${rot}) scale(${k})" opacity="${op}">${s}</g>`;
const tx = (s, x, y, h, c = ENCRE, k = '', plus = '') => `<text x="${x}" y="${y}" font-size="${h}" fill="${c}" text-anchor="middle" class="${k}" ${plus}>${s}</text>`;
const DEFS = `<defs><radialGradient id="vig" cx=".5" cy=".46" r=".8"><stop offset=".55" stop-color="#1b1020" stop-opacity="0"/><stop offset="1" stop-color="#1b1020" stop-opacity=".42"/></radialGradient>
<radialGradient id="halo"><stop offset="0" stop-color="#fff3c4" stop-opacity=".9"/><stop offset="1" stop-color="#fff3c4" stop-opacity="0"/></radialGradient>
<linearGradient id="ombre" x1="0" y1="0" x2="0" y2="1"><stop offset=".5" stop-color="#1b1020" stop-opacity="0"/><stop offset="1" stop-color="#1b1020" stop-opacity=".28"/></linearGradient>
<radialGradient id="boule" cx=".34" cy=".3" r=".8"><stop offset=".3" stop-color="#fff" stop-opacity=".22"/><stop offset=".55" stop-color="#1b1020" stop-opacity="0"/><stop offset="1" stop-color="#1b1020" stop-opacity=".42"/></radialGradient></defs>`;
const fond = (c) => `<rect x="-120" y="-120" width="1320" height="2160" fill="${c}"/>`;
const rayons = (t, c, x = 540, y = 900, n = 16) => Array.from({ length: n }, (_, i) => `<path d="M0 0 L1900 ${-1900 * Math.tan(Math.PI / n / 2)} V${1900 * Math.tan(Math.PI / n / 2)}z" fill="${c}" transform="translate(${x} ${y}) rotate(${i * 360 / n + t * 6})"/>`).join('');
const VIG = '<rect x="-120" y="-120" width="1320" height="2160" fill="url(#vig)"/>';
const sol = (c, y = 1330, b = 26) => P(`M-140 ${y} Q200 ${y - b} 540 ${y} T1220 ${y} V2100 H-140z`, c) + `<rect x="-120" y="${y}" width="1320" height="760" fill="url(#ombre)"/>`;
const etoiles = (t, n, h, c = '#ffe9bd') => Array.from({ length: n }, (_, i) => { const r = 4 + alea(i + 7) * 9, x = alea(i) * 1080, y = alea(i + 99) * h, k = .5 + .5 * Math.abs(sin(t, 1.7, i)); return `<path d="M${x} ${y - r * 2} L${x + r * .4} ${y - r * .4} L${x + r * 2} ${y} L${x + r * .4} ${y + r * .4} L${x} ${y + r * 2} L${x - r * .4} ${y + r * .4} L${x - r * 2} ${y} L${x - r * .4} ${y - r * .4}z" fill="${c}" opacity="${k}"/>`; }).join('');
const eclat = (x, y, r, c = '#fff') => `<path d="M${x} ${y - r} Q${x} ${y} ${x + r} ${y} Q${x} ${y} ${x} ${y + r} Q${x} ${y} ${x - r} ${y} Q${x} ${y} ${x} ${y - r}z" fill="${c}"/>`;
// Étiquette de rubrique, tout en haut, et grand mot dont les lettres tombent une à une.
const puce = (s) => { const l = s.length * 31 + 76; return R(540 - l / 2, 176, l, 82, 41, CREME, 0) + tx(s.toUpperCase(), 540, 236, 46, ENCRE, '', 'letter-spacing="2"'); };
function titre(s, t, a, c = CREME, y = 420, o = ENCRE, max = 168) {
  // Plus de douze lettres : deux lignes, sinon le mot devient trop petit sur un téléphone.
  if (s.length > 12 && s.includes(' ')) { const m = [...s.matchAll(/ (?![?!»])/g)].map(z => z.index).sort((p, q) => Math.abs(p - s.length / 2) - Math.abs(q - s.length / 2))[0]; if (m) return titre(s.slice(0, m), t, a, c, y - 30, o, 132) + titre(s.slice(m + 1), t, a + .08, c, y + 98, o, 132); }
  const U = [...s.toUpperCase()], W = (ch) => 'MWŒ'.includes(ch) ? 1 : 'IJ.,\'’!1'.includes(ch) ? .46 : ch === ' ' ? .32 : 'EFLSTÉÈ'.includes(ch) ? .72 : .82;
  const tot = U.reduce((n, ch) => n + W(ch), 0), h = Math.min(max, 960 / tot); let x = 540 - tot * h / 2, r = '';
  U.forEach((ch, i) => { const w = W(ch) * h, k = ap(t, a + i * .022, 2.4); if (ch !== ' ' && k > .001) r += G(x + w / 2, y - (1 - cl(k)) * 70, Math.max(.01, k), (1 - k) * 14, tx(ch, 6, 9, h, o, 't', TR_(Math.max(8, h * .12), o)) + tx(ch, 0, 0, h, c, 't')); x += w; });
  return r;
}
const coeur = (x, y, k, c = '#ff4f6d', rot = 0, w = 10) => G(x, y, k, rot, P('M0 70 C-130 -10 -100 -110 -36 -96 Q-8 -88 0 -58 Q8 -88 36 -96 C100 -110 130 -10 0 70z', c, w) + L('M-62 -56 q8 -22 28 -18', '#fff', 9));
const bulle = (x, y, l, h, s, k, rot = 0, c = '#fff', ct = ENCRE, tail = 70, pointe = -60) => G(x, y, k, rot, P(`M${pointe - 34} ${h / 2 - 12} L${pointe - 20} ${h / 2 + 62} L${pointe + 44} ${h / 2 - 12}`, c) + R(-l / 2, -h / 2, l, h, 46, c) + R(pointe - 26, h / 2 - 30, 62, 24, 0, c, 0) + s.map((z, i) => tx(z, 0, tail * .35 + (i - (s.length - 1) / 2) * tail * 1.08, tail, ct)).join(''));
const paquerette = (x, y, k, rot = 0, visage = '') => G(x, y, k, rot, Array.from({ length: 12 }, (_, i) => `<ellipse cx="0" cy="-74" rx="24" ry="52" fill="#fff" ${TR_(7)} transform="rotate(${i * 30})"/>`).join('') + C(0, 0, 44, OR, 8) + visage);
const tige = (x, y, h, k = 1) => L(`M${x} ${y} Q${x + 18} ${y - h / 2} ${x} ${y - h}`, ENCRE, 30 * k) + L(`M${x} ${y} Q${x + 18} ${y - h / 2} ${x} ${y - h}`, '#3fa35b', 14 * k);
const feuille = (x, y, k, rot) => G(x, y, k, rot, P('M0 0 Q50 -60 130 -30 Q80 40 0 0z', '#3fa35b', 8));
const nuage = (x, y, k, c = CREME, w = 10) => G(x, y, k, 0, P('M-150 50 Q-210 40 -190 -20 Q-170 -70 -110 -50 Q-80 -130 0 -110 Q70 -130 100 -60 Q180 -70 180 0 Q180 50 130 50z', c, w));
const lune = (x, y, r, c = '#fff1c2') => C(x, y, r * 1.7, 'url(#halo)', 0) + C(x, y, r, c) + [[-.35, -.3, .2], [.3, .1, .26], [-.15, .42, .15], [.35, -.5, .12]].map(([a, b, q]) => C(x + a * r, y + b * r, q * r, '#ecd79a', 0)).join('') + C(x, y, r, 'url(#boule)', 0);
const planete = (x, y, r, c, bandes, t) => C(x, y, r * 1.5, 'url(#halo)', 0) + `<clipPath id="pl${Math.round(x + r)}"><circle cx="${x}" cy="${y}" r="${r}"/></clipPath>` + C(x, y, r, c) + `<g clip-path="url(#pl${Math.round(x + r)})">` + bandes.map(([dy, h, cc], i) => `<path d="M${x - r * 1.4} ${y + dy * r} q${r * .7} ${sin(t, 1, i) * 20 - 30} ${r * 1.4} 0 t${r * 1.4} 0 v${h * r} q${-r * .7} 30 ${-r * 1.4} 0 t${-r * 1.4} 0z" fill="${cc}"/>`).join('') + '</g>' + C(x, y, r, 'url(#boule)') ;
const yeux = (x, y, e, t, w = 24, regard = [0, 0], ferme = 0) => [-1, 1].map(c => (ferme || (t + .7) % 2.9 < .1) ? L(`M${x + c * e - w} ${y} q${w} ${w * .9} ${w * 2} 0`, ENCRE, 9) : E(x + c * e, y, w, w * 1.2, '#fff', 8) + C(x + c * e + regard[0] * w * .4, y + regard[1] * w * .5, w * .55, ENCRE, 0) + C(x + c * e + regard[0] * w * .4 + 4, y + regard[1] * w * .5 - 6, w * .18, '#fff', 0)).join('');
// Petits passants sans visage détaillé : ils servent de foule.
const gens = (x, y, k, haut, peau, chev, o = {}) => G(x, y, k, o.rot || 0, `<g transform="scale(${o.sens || 1} 1)">` + R(-42, -70, 32, 74, 10, '#2c2450', 8) + R(10, -70, 32, 74, 10, '#2c2450', 8) + P('M-62 -60 L-50 -220 Q0 -250 50 -220 L62 -60z', haut, 9) + (o.bras === 'pousse' ? L('M20 -180 L122 -190', ENCRE, 46) + L('M20 -180 L122 -190', haut, 30) + C(128, -190, 20, peau, 8) : o.bras === 'haut' ? L('M-46 -190 L-92 -290 M46 -190 L92 -290', ENCRE, 42) + L('M-46 -190 L-92 -290 M46 -190 L92 -290', haut, 26) + C(-94, -296, 20, peau, 8) + C(94, -296, 20, peau, 8) : '') + C(0, -290, 58, peau, 9) + P('M-62 -290 Q-66 -366 0 -362 Q66 -366 62 -290 Q30 -330 0 -326 Q-40 -328 -62 -290z', chev, 9) + C(-18, -286, 6, ENCRE, 0) + C(22, -286, 6, ENCRE, 0) + (o.bouche === 'o' ? E(4, -258, 10, 13, ENCRE, 0) : L('M-10 -262 q12 12 26 0', ENCRE, 6)) + '</g>');
const calendrier = (x, y, k, rot, haut, gros, c) => G(x, y, k, rot, R(-170, -190, 340, 400, 30, CREME) + P('M-170 -90 V-160 Q-170 -190 -140 -190 H140 Q170 -190 170 -160 V-90z', c) + [-90, 90].map(a => R(a - 14, -226, 28, 76, 14, '#d9dbe8', 8)).join('') + tx(haut, 0, -112, Math.min(64, 430 / haut.length), '#fff') + tx(gros, 0, 130, gros.length > 2 ? 110 : 210, ENCRE, 't'));
const carton = (x, y, l, h, s = '') => R(x - l / 2, y - h, l, h, 8, '#d49a5c') + P(`M${x - l / 2} ${y - h} l-50 -46 h${l * .5} l20 46z M${x + l / 2} ${y - h} l50 -46 h${-l * .5} l-20 46z`, '#e5b57b') + (s ? tx(s, x, y - h / 2 + 20, 56, '#6b3f1c') : '');
