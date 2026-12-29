// Scènes communes à tous les signes. T('mot') = instant où ce mot est dit. F = réglages du signe (signes/*.js).
const FICHES = {}; let F;
const masc = (t, x, y, e, o) => F.mascotte(t, x, y, e * (F.taille || 1), o);
const idx = (id) => M.scenes.findIndex(s => s.id === id);
function entete(t, si) {
  const k = si ? 1 : .94 + .06 * ease(t / .3), p = t / M.duree;
  return `<rect x="0" y="0" width="${1080 * p}" height="12" fill="${OR}"/>` + `<g transform="translate(540 318) scale(${k})">` + tx(M.signe.toUpperCase(), 0, 0, M.signe.length > 8 ? 124 : 142, '#fff4dc', 't') + tx('la fiche complète', 0, 66, 54, OR, 'i') + '</g>';
}
// Chaque nouvelle carte arrive par-dessous, comme une fiche qu'on tourne.
function carte(si, lt, dedans) {
  const k = si ? saute(lt * 1.9) : 1, y = (1 - k) * 90, r = (1 - k) * (si % 2 ? 5 : -5);
  return `<g transform="translate(540 868)">` + `<rect x="-425" y="-400" width="850" height="800" rx="46" fill="#cbb98f" transform="rotate(${si % 2 ? 2.4 : -2.4})"/>` + `<g transform="translate(0 ${y}) rotate(${r})"><rect x="-430" y="-405" width="860" height="810" rx="46" fill="${CREME}" filter="url(#om)"/><rect x="-404" y="-379" width="808" height="758" rx="30" fill="none" stroke="${OR}" stroke-width="5"/>${dedans}</g></g>`;
}
const titre = (s) => tx(s.toUpperCase(), 0, -296, 46, VIOLET);
const valeur = (s, k, c = BORD, y = 330, t = 104) => G(0, y, k, 0, tx(s, 0, 0, s.length > 12 ? t * .84 : t, c, 't'));
const cal = (x, y, mois, j, k, c = BORD, e = 1) => G(x, y, k * e, 0, R(-140, -150, 280, 300, 26, '#fff') + P('M-140 -76 V-124 Q-140 -150 -114 -150 H114 Q140 -150 140 -124 V-76z', c) + [-70, 70].map(a => R(a - 9, -178, 18, 52, 9, OR)).join('') + tx(mois, 0, -94, mois.length > 10 ? 36 : 42, '#fff') + tx(j, 0, 92, 150, ENCRE, 't'));
function recap(t, ouvert, secret) {
  let s = ''; F.lignes.forEach(([a, b], i) => { const y = -318 + i * 56, k = typeof ouvert === 'number' ? cl((ouvert - i * .07) / .2) : 1; s += `<g opacity="${k}">` + tx(a, -372, y, 33, VIOLET, '', 'start') + tx(b, 372, y, b.length > 30 ? 30 : 37, ENCRE, '', 'end') + `<path d="M-372 ${y + 16} H372" stroke="${OR}" stroke-width="2.5" opacity=".55"/></g>`; });
  return s + secret;
}
const nuit = (id, s) => `<clipPath id="${id}"><rect x="-404" y="-379" width="808" height="758" rx="30"/></clipPath><g clip-path="url(#${id})"><rect x="-404" y="-379" width="808" height="758" fill="#231854"/>` + Array.from({ length: 40 }, (_, i) => `<circle cx="${-400 + alea(i) * 800}" cy="${-370 + alea(i + 30) * 740}" r="${2 + alea(i + 9) * 3}" fill="#ffe9bd" opacity="${.4 + .5 * Math.abs(Math.sin(i * 7))}"/>`).join('') + s + '</g>';
const secretFerme = (t) => `<g transform="scale(${1 + .02 * Math.sin(t * 9)})">` + R(-380, 296, 760, 68, 22, BORD, '') + tx('Dernière ligne : à la fin', 0, 343, 40, '#fff') + '</g>';
// Outils partagés par les scènes propres à chaque signe.
const saut1 = (t, d, v = 1.8) => saute((t - d) * v);
const bulle = (x, y, s, c, ct, k, w, h = 92, taille = 42) => G(x, y, k, 0, R(-w / 2, -h / 2, w, h, 40, c, '') + tx(s, 0, taille * .36, taille, ct));
const tel = (x, y, w, h, dedans, rot = 0) => G(x, y, 1, rot, R(-w / 2, -h / 2, w, h, 50, '#1c1433') + R(-w / 2 + 22, -h / 2 + 22, w - 44, h - 44, 34, CREME, '') + dedans);
const annonce = (t, lt) => `<g opacity=".15">` + recap(t, 9, '') + '</g>' + G(0, -30, saute(lt * 1.6), 0, R(-380, -90, 760, 180, 30, BORD, '') + tx('Dernière ligne', 0, 26, 88, '#fff', 't'));
// Petite tête de figurant. b : 'sourire' | 'rire' | 'moue' | 'plat'
const tete = (x, y, e, peau, chev, b, r = 0) => G(x, y, e, 0, P('M-96 10 C-110 -110 110 -110 96 10', chev) + C(0, 0, 84, peau) + P('M-84 -14 C-70 -96 70 -96 84 -14 Q20 -40 -20 -46 Q-50 -20 -84 -14z', chev) + (b === 'rire' ? P('M-44 -2 q14 -20 28 0 M16 -2 q14 -20 28 0') + P('M-36 24 q36 56 72 0z', '#8c2038') : C(-30 + r * 9, 0, 10, ENCRE, '') + C(30 + r * 9, 0, 10, ENCRE, '') + P(b === 'sourire' ? 'M-28 32 q28 26 56 0' : b === 'moue' ? 'M-26 44 q26 -22 52 0' : 'M-24 38 H24')));
const listeCochee = (t, l) => R(-330, -240, 660, 400, 22, '#fff') + l.map(([a, b, d, non], i) => { const k = saut1(t, d), y = -140 + i * 118; return R(-290, y - 44, 60, 60, 12, '#efe3c8') + (k > .1 ? P(non ? `M-280 ${y - 34} l40 40 m0 -40 l-40 40` : `M-280 ${y - 14} l18 20 l34 -44`, 'none', `stroke="${BORD}" stroke-width="13" stroke-linecap="round" stroke-linejoin="round"`) : '') + tx(a, -200, y + 6, 46, ENCRE, '', 'start') + G(200, y + 6, k, 0, tx(b, 0, 0, b.length > 8 ? 38 : 48, BORD, 'i')); }).join('');
const yeux = (o, a, b, y, r = 24) => [a, b].map((k, i) => { const rx = (o.regard || 0) * 8; return o.yeux === 'joie' ? P(`M${k - r * .7} ${y + 6} q${r * .7} ${-r} ${r * 1.4} 0`) : C(k, y, r, '#fff') + C(k + rx, y + 2, r * .48, ENCRE, '') + C(k + rx + 4, y - 4, r * .17, '#fff', '') + (o.yeux === 'malin' ? P(`M${k - r * 1.1} ${y - r + (i ? 0 : -8)} L${k + r * 1.1} ${y - r + (i ? -8 : 0)}`, 'none', `stroke="${ENCRE}" stroke-width="10" stroke-linecap="round"`) : ''); }).join('');
const joues = (a, b, y) => [a, b].map(x => `<ellipse cx="${x}" cy="${y}" rx="14" ry="9" fill="#ff8d8d" opacity=".6"/>`).join('');
const PLANETES = {
  Mars: ['#c9502f', () => C(0, 0, 150, '#c9502f') + P('M-120 -50 Q-20 -10 90 -70 M-140 30 Q0 80 130 20', 'none', `stroke="#96341c" stroke-width="16" stroke-linecap="round"`) + C(40, 60, 24, '#96341c', '') + C(-60, 10, 16, '#96341c', '')],
  Pluton: ['#5b3fa8', (t) => C(0, 0, 118, '#8d7fb8') + P('M-10 80 C-90 20 -50 -40 -8 -20 C30 -50 80 10 -10 80z', '#e8dcff', '') + eclats(138, 10, t, VIOLET)],
  Saturne: ['#9a6a1c', () => { const an = (d) => P(d, 'none', `stroke="${ENCRE}" stroke-width="38" stroke-linecap="round"`) + P(d, 'none', `stroke="${OR}" stroke-width="22" stroke-linecap="round"`); return `<g transform="rotate(-16)">` + an('M-172 0 A172 48 0 0 1 172 0') + C(0, 0, 112, '#e6c078') + P('M-92 -44 Q0 -20 92 -44 M-104 34 Q0 62 104 34', 'none', 'stroke="#c4964a" stroke-width="14" stroke-linecap="round"') + an('M-172 0 A172 48 0 0 0 172 0') + '</g>'; }],
  Uranus: ['#1d8c9c', () => `<g transform="rotate(14)">` + `<path d="M0 -172 A40 172 0 0 1 0 172" fill="none" stroke="#a9b6c9" stroke-width="12"/>` + C(0, 0, 122, '#8fdde2') + P('M-104 -40 Q0 -64 104 -40 M-112 34 Q0 10 112 34', 'none', 'stroke="#c8f3f3" stroke-width="14" stroke-linecap="round"') + `<path d="M0 -172 A40 172 0 0 0 0 172" fill="none" stroke="#a9b6c9" stroke-width="12"/></g>`],
  Neptune: ['#2d55b8', () => C(0, 0, 140, '#3f6fd6') + P('M-118 -52 Q-30 -20 60 -58 M-128 24 Q0 66 126 14 M-60 92 Q10 106 70 80', 'none', 'stroke="#8db4ff" stroke-width="14" stroke-linecap="round"') + `<ellipse cx="46" cy="-16" rx="34" ry="19" fill="#24408c"/>`],
  Jupiter: ['#a55a2a', () => C(0, 0, 152, '#ecc79a') + ['M-138 -58 H138', 'M-150 -8 H150', 'M-138 58 H138'].map((d, i) => P(d, 'none', `stroke="${['#c98a56', '#d99f6c', '#b9764a'][i]}" stroke-width="${[24, 16, 26][i]}"`)).join('') + `<ellipse cx="60" cy="58" rx="36" ry="24" fill="#c4452f" ${TR}/>` + C(0, 0, 152, 'none')] };
const GEMMES = {
  taille: (a, b) => P('M-110 -150 H110 L200 -40 L0 180 L-200 -40z', a) + P('M-110 -150 L-70 -40 L0 180 L70 -40 L110 -150z', b) + P('M-200 -40 H200 M-70 -40 L0 -150 L70 -40') + P('M-120 -120 L-150 -70', 'none', 'stroke="#fff" stroke-opacity=".7" stroke-width="12" stroke-linecap="round"'),
  galet: (a, b) => `<ellipse cx="0" cy="10" rx="190" ry="150" fill="${a}" ${TR}/><ellipse cx="0" cy="-4" rx="150" ry="112" fill="${b}"/>` + P('M-108 -44 Q-70 -98 0 -104', 'none', 'stroke="#fff" stroke-opacity=".85" stroke-width="16" stroke-linecap="round"') + P('M40 -98 h6', 'none', 'stroke="#fff" stroke-opacity=".85" stroke-width="16" stroke-linecap="round"'),
  cristaux: (a, b) => [[-120, 60, -30, .8], [120, 60, 28, .85], [-50, 20, -10, 1.05], [55, 30, 10, 1], [0, 0, 0, 1.25]].map(([x, y, r, e]) => G(x, y + 100, e, r, P('M-48 40 V-140 L0 -210 L48 -140 V40z', a) + P('M-14 40 V-130 L0 -210 L48 -140 V40z', b))).join('') + P('M-210 150 Q-150 90 -80 120 Q0 80 90 120 Q160 95 210 150 Q0 200 -210 150z', '#7c748c'),
  emeraude: (a, b) => P('M-110 -160 H110 L170 -100 V100 L110 160 H-110 L-170 100 V-100z', a) + P('M-70 -100 H70 L105 -65 V65 L70 100 H-70 L-105 65 V-65z', b) + P('M-110 -160 L-70 -100 M110 -160 L70 -100 M170 -100 L105 -65 M170 100 L105 65 M110 160 L70 100 M-110 160 L-70 100 M-170 100 L-105 65 M-170 -100 L-105 -65') + P('M-60 -60 L-30 -80 M-70 -10 L10 -80', 'none', 'stroke="#fff" stroke-opacity=".85" stroke-width="13" stroke-linecap="round"') };
const JOURS = ['Lundi', 'Mardi', 'Mercredi', 'Jeudi', 'Vendredi', 'Samedi', 'Dimanche'];
const petit = (s) => s.toLowerCase();
const SCENES = {
  dates(t, lt, T) { const [[ma, ja], [mb, jb]] = F.dates, a = T(ja), b = T(jb), s = (d) => 1 + .12 * Math.sin(cl((t - d) / .3) * 3.14); return masc(t, 40, 225, 1.25, { yeux: 'malin', pince: .5 + .5 * Math.sin(t * 6) }) + cal(-190, -130, ma, ja, s(a), BORD, 1.08) + cal(190, -130, mb, jb, s(b), VIOLET, 1.08); },
  promesse(t, lt, T) {
    const m = T('dernière'), f = T(F.secret); if (t < m) return recap(t, lt * 1.0, secretFerme(t));
    const z = ease((t - m) / .35); return `<g opacity="${1 - z * .85}">` + recap(t, 9, '') + '</g>' + G(0, mix(330, -40, z), mix(1, 1.05, z), 0, R(-380, -80, 760, 160, 30, BORD, '') + tx('Dernière ligne', 0, -10, 62, '#fff', 't') + tx('? ? ?', 0, 56, 56, OR)) + masc(t, 20, 285, .8, { yeux: t > f ? 'joie' : 'malin', regard: Math.sin(t * 4) });
  },
  planetes(t, lt, T) {
    const n = F.planetes.length, bas = F.planeteMot ? pastille(F.planeteMot[0], 0, 325, saut1(t, T(F.planeteMot[1])), VIOLET, '#fff', 48) : '';
    return titre(n > 1 ? 'Tes planètes' : 'Ta planète') + F.planetes.map((p, i) => { const x = n > 1 ? (i ? 205 : -195) : 0, k = saut1(t, T(petit(p))), e = n > 1 ? 1 : 1.25, [c, d] = PLANETES[p]; return (k < .5 ? attente(x, -20, 120 * e, t) : '') + G(x, -20, k * e, 0, d(t)) + G(x, 240, k, 0, tx(p, 0, 0, n > 1 ? 80 : 96, c, 't')); }).join('') + bas;
  },
  jour(t, lt, T) {
    const n = JOURS.indexOf(F.jour), k = saut1(t, T(petit(F.jour))); return titre('Ton jour de chance') + JOURS.map((l, i) => { const on = i === n ? cl(k, 0, 1.3) : 0, x = -330 + i * 110; return R(x - 46, -170, 92, 120, 20, on > .1 ? BORD : '#efe3c8', on > .1 ? TR : '') + tx(l[0], x, -88, 62, on > .1 ? '#fff' : '#a3937a'); }).join('') + masc(t, 10, 165, .78, { yeux: k > .2 ? 'joie' : 'ouverts', pince: k > .2 ? 1 : 0 }) + valeur(F.jour, k);
  },
  couleurs(t, lt, T) {
    const pot = (x, c, k, n) => (k < .5 ? attente(x, 10, 120, t) : '') + G(x, -20, k, 0, R(-130, -120, 260, 270, 24, '#fff') + `<ellipse cx="0" cy="-120" rx="130" ry="36" fill="${c}" ${TR}/>` + P(`M-130 -110 V30 Q-105 70 -80 30 V-10 Q-55 -30 -30 10 V70 Q-5 110 20 70 V0 Q50 -30 75 10 V40 Q105 70 130 20 V-110 Q0 -40 -130 -110z`, c)) + G(x, 270, k, 0, tx(n, 0, 0, F.couleurs.some(c => c[0].length > 9) ? 46 : 74, c, 't'));
    return titre('Tes couleurs') + F.couleurs.map(([n, c], i) => pot(i ? 200 : -200, c, saut1(t, T(petit(n.split(' ')[0]))), n)).join('');
  },
  pierre(t, lt, T) {
    const [n, m, a, b, g] = F.pierre, k = saut1(t, T(m)); return titre('Ta pierre') + G(0, -20, .55 + .45 * cl(k, 0, 1.2), Math.sin(t * 2) * 4, (k > .1 ? eclats(250, 14, t) : '') + GEMMES[g](a, b)) + valeur(n, k);
  },
  metal(t, lt, T) {
    const h = T('chiffre') - .15, [n, m, c, dessin] = F.metal; if (t < h) { const k = saut1(t, T(m)); return titre('Ton métal') + G(0, -20, .6 + .4 * cl(k, 0, 1.2), -8 + Math.sin(t * 2) * 3, dessin(t)) + valeur(n, k, c); }
    const k = saute((t - T(F.chiffre[1])) * 1.6); return titre('Ton chiffre') + G(0, 20, 1, 0, eclats(270, 16, t)) + G(0, 150, .5 + .5 * cl(k, 0, 1.25), 0, tx(F.chiffre[0], 0, 0, 500, BORD, 't'));
  },
  commentaire(t, lt, T) { const a = T(petit(M.signe)), n = M.signe.slice(0, Math.max(0, Math.floor((t - a) / .07))), e = t > a + .75; return G(0, -120, 1, 0, R(-370, -85, 740, 170, 85, '#fff') + C(-290, 0, 48, '#d9c6f0') + glyphe(M.signe, -290, 0, 1, VIOLET) + tx(n || 'Ajouter un commentaire…', -220, 20, n ? 62 : 36, n ? ENCRE : '#a3937a', '', 'start') + G(292, 0, e ? 1 + .15 * Math.sin(cl((t - a - .75) / .3) * 3.14) : .9, 0, C(0, 0, 50, e ? BORD : '#d8cbb0') + P('M-16 -22 L26 0 L-16 22z', '#fff', ''))) + masc(t, 30, 250, 1.3, { yeux: 'joie', pince: .5 + .5 * Math.sin(t * 9) }); },
  compat(t, lt, T) { return titre('En amour, ça colle') + F.compat.map(([n, c], i) => { const x = i % 2 ? 200 : -200, y = i > 1 ? 185 : -130, k = saut1(t, T(petit(n))); return (k < .5 ? attente(x, y - 20, 88, t) : '') + G(x, y - 20, k, 0, C(0, 0, 94, c) + glyphe(n, 0, 0, 2.1, '#fff')) + G(x, y + 132, k, 0, tx(n, 0, 0, 54, c, 't')); }).join('') + coeur(0, 20, .75 + .06 * Math.sin(t * 9), BORD); },
  metiers(t, lt, T) {
    const c = T(F.tout[1]) - .25, ic = F.icones(t);
    return titre('Tes métiers') + F.metiers.map((n, i) => { const x = i % 2 ? 200 : -200, y = i > 1 ? 130 : -150, k = saut1(t, T(petit(n.split(' ')[0]))); return (k < .5 ? attente(x, y - 40, 84, t) : '') + G(x, y - 40, k, 0, ic[i]) + G(x, y + 102, k, 0, tx(n, 0, 0, n.length > 12 ? 42 : 54, ENCRE, 't')); }).join('') + (t > c ? pastille(F.tout[0], 0, 325, saut1(t, c), BORD, '#fff', F.tout[0].length > 22 ? 38 : 52) : '');
  },
  ciel(t, lt, T) {
    const [mois, j, quoi] = F.ciel, k = saute((t - T(j)) * 1.7), l = saute((t - T(j)) * 1.2), y = mix(300, -150, cl(l, 0, 1.1));
    const lune = `<circle r="215" fill="#ffe3a0" opacity=".18"/><circle r="165" fill="#ffe3a0"/>` + [[-50, -40, 30], [50, 30, 40], [-30, 70, 20], [60, -70, 18]].map(([x, y, r]) => `<circle cx="${x}" cy="${y}" r="${r}" fill="#eac878"/>`).join('');
    // Éclipse annulaire : la Lune passe devant et laisse un anneau.
    const e = quoi === 'eclipse' ? mix(330, 0, ease((t - T('éclipse') + .3) / 1.1)) : 0;
    const astre = quoi === 'lune' ? lune : `<circle r="225" fill="#ffd166" opacity=".2"/>` + eclats(182, 18, t) + `<circle r="165" fill="#ffd166"/><clipPath id="sol"><circle r="165"/></clipPath><g clip-path="url(#sol)"><circle cx="${e}" cy="${-e * .3}" r="142" fill="#1a1140"/></g>`;
    return nuit('ciel', G(190, y, 1, 0, astre) + cal(-200, -90, mois, j, k, BORD, 1.1) + masc(t, 40, 285, .95, { yeux: 'joie', pince: l > .3 ? 1 : 0 }));
  },
  fin(t, lt, T) {
    const f = T('ton', 1); if (t < f) return recap(t, 9, R(-380, 296, 760, 68, 22, BORD, '') + tx(F.derniere, 0, 342, 38, '#fff'));
    const z = ease((t - f) / .3); return masc(t, 30, 285, F.taille ? 1 : 1.15, { yeux: 'joie', pince: M.signe === 'Verseau' ? 0 : 1 }) + G(0, -190, .7 + .3 * z, 0, tx('Ton portrait', 0, -50, 112, BORD, 't') + tx('2027', 0, 44, 100, VIOLET, 'i')) + pastille('Offert', 0, -60, saut1(t, T('offert')), OR, ENCRE, 56) + pastille('ton2027.app', 0, 40, saut1(t, T('lien')), BORD, '#fff', 60);
  },
};
