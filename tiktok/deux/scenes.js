// Deux personnes du même signe, nées un mois différent. Les scènes sont décrites dans textes/SIGNE.json.
// T(mot) = instant où ce mot est dit. Repères : cadeau y 190, mois y 305, titre y 440, personnages posés à y 1395.
const PAIRES = [
  { peau: 'mat', cheveux: '#33211c', coupe: 'boucles' }, { peau: 'clair', cheveux: '#231a2e', coupe: 'carre' },
  { peau: 'clair', cheveux: '#c98a3a', coupe: 'carre' }, { peau: 'mat', cheveux: '#5a3322', coupe: 'plat' }];
function preparer() {
  const p = PAIRES[M.look], [a, b] = M.coul;
  LOOKS.A = { ...p, haut: '#fff4dc', haut2: '#e2d2ab', bas: '#2f2350', chaussure: '#ffd98a', motif: 'rayuresA', sens: 1 };
  LOOKS.B = { ...p, haut: '#ffd23f', haut2: '#e0a91c', bas: '#2f2350', chaussure: '#fff4dc', motif: 'etoiles', sens: -1, lunettes: 1 };
}
const OMB = 'stroke="#1a1033" stroke-width="18" paint-order="stroke" stroke-linejoin="round"';
const nomMois = (q) => M.signe + ' ' + M.de[q] + M.mois[q];
const fondQui = (t, q) => fond(M.coul[q][0]) + rayons(t * 2, 540, 1000, M.coul[q][1]) + `<ellipse cx="540" cy="1400" rx="620" ry="70" fill="#120a26" opacity=".22"/>`;
const grand = (s, y, k = 1, c = '#fff', max = 104) => G(540, y, k, 0, tx(s, 0, 0, Math.min(max, 1640 / s.length), c, { k: 't', p: OMB }));
const cadeau = () => R(150, 146, 780, 74, 37, '#1a1033', 'opacity=".82"') + coeur(192, 188, .42, '#ff7d8f') + tx("Ton mois de l'amour 2027 offert, lien en bio", 566, 195, 31, '#ffe3a0');
const bord = (s, k) => `<g filter="url(#om)">${s}</g>`;
const barre = (x, y, l) => `<path d="M${x} ${y} h${l}" stroke="#d6374f" stroke-width="9" stroke-linecap="round"/>`;
const ACCESSOIRES = {
  bulles: (t, k, [l], d, T, m) => { const w = Math.max(...l.map(s => s.length)) * 33 + 90; return bulle(735, 720, Math.min(w, 545), 90 + l.length * 66, l, k, m ? 150 : -150, 150 + l.length * 12, '#fff', '#2a1a40', 58, 2); },
  gros: (t, k, [n, s]) => G(735, 730, k, 4 + Math.sin(t * 3), bord(R(-265, -190, 530, 380, 44, '#fff4dc')) + tx(n, 0, 30, Math.min(190, 770 / n.length), '#d6374f', { k: 't' }) + tx(s, 0, 125, Math.min(52, 860 / s.length), '#2a1a40')),
  liste: (t, k, [l], d) => G(735, 750, Math.min(1, k + .001), 2, bord(R(-265, -230, 530, 440, 34, '#fff4dc')) + l.map((s, i) => { const non = s[0] === '!', n = non ? s.slice(1) : s, q = saute((t - d - i * .38) * 1.8), y = -120 + i * 130; return R(-225, y - 42, 70, 70, 16, '#e8d9b4') + G(-190, y - 7, q, 0, `<path d="${non ? 'M-20 -20 L20 20 M20 -20 L-20 20' : 'M-22 0 L-6 18 L26 -22'}" fill="none" stroke="${non ? '#d6374f' : '#1f8f6a'}" stroke-width="14" stroke-linecap="round" stroke-linejoin="round"/>`) + tx(n, -130, y + 12, Math.min(52, 620 / n.length), '#2a1a40', { a: 'start' }); }).join('')),
  // Message qui s'écrit ligne par ligne, puis disparaît quand le mot « efface » est dit.
  message: (t, k, [l, ef], d, T) => { const e = ef ? cl((t - T(ef)) / .5) : 0; return G(745, 900, Math.min(1, k + .001), 4, telephone(480, 720, l.map((s, i) => { const q = saute((t - d - i * .3) * 1.8) * (1 - cl(e * 1.6 - (l.length - 1 - i) * .15)); return G(0, -210 + i * 108, q, 0, R(-195, -44, 390, 88, 40, '#ef6a5b') + tx(s, 0, 14, Math.min(40, 600 / s.length), '#fff')); }).join('') + (e >= 1 ? tx('Message effacé', 0, 10, 42, '#a9a4bd') : ''))); },
  coeurs: (t, k) => k <= 0 ? '' : [[620, 760, 2.2], [810, 640, 3], [930, 850, 1.8], [740, 930, 1.6], [560, 610, 1.4], [960, 560, 1.4]].map(([x, y, e], i) => coeur(x, y + Math.sin(t * 4 + i * 2) * 26, e * cl(k * 1.4 - i * .12, 0, 1.15), i % 2 ? '#ffb3c0' : '#ff5f78', Math.sin(t * 3 + i) * 12)).join(''),
  etagere: (t, k, _, d) => { const r = mix(17, 0, ease((t - d) / .5)); return G(745, 760, 1, r, bord(R(-250, 0, 500, 38, 8, '#a8683a')) + [[-190, 170, 56, '#ef6a5b'], [-126, 200, 48, '#ffd23f'], [-70, 150, 60, '#2f9c8f'], [0, 185, 50, '#5f7bf0']].map(([x, h, w, c]) => R(x, -h, w, h, 6, c)).join('') + `<path d="M120 0 h90 l-12 -84 h-66z" fill="#d98452"/>` + [[165, -120, 34], [135, -105, 26], [196, -104, 26]].map(([x, y, q]) => C(x, y, q, '#3fae76')).join('')) + G(925, 960, k, -30 + Math.sin(t * 14) * 14 * (t < d + .9), R(-14, -20, 28, 170, 10, '#8a5a34') + R(-62, -66, 124, 56, 12, '#aeb6c6')); },
  gateau: (t, k) => G(745, 880, Math.max(k, .001), 0, `<ellipse cx="0" cy="70" rx="230" ry="42" fill="#fff"/><ellipse cx="0" cy="62" rx="180" ry="28" fill="#e3e0ef"/><path d="M-140 50 V-70 L130 -110 V40z" fill="#f3c48a"/><path d="M-140 0 L130 -36 V-10 L-140 26z" fill="#ef6a5b"/><path d="M-140 -70 L130 -110 L110 -150 Q-20 -170 -140 -70z" fill="#fff4f6"/><path d="M-140 -70 L130 -110 v26 q-20 26 -45 6 q-24 30 -50 8 q-24 28 -50 8 q-26 28 -50 8 q-20 24 -45 4z" fill="#fff4f6"/>` + C(20, -168, 32, '#d6374f') + `<path d="M22 -198 q14 -40 44 -44" stroke="#2f8f5b" stroke-width="8" fill="none" stroke-linecap="round"/>`) + (k > .5 ? [0, 1, 2].map(i => coeur(600 + i * 150, 640 + Math.sin(t * 4 + i) * 18, 1.1, '#ffb3c0')).join('') : ''),
};
const POSES = { joie: { mg: [-150, -430], pg: -1 }, malin: { mg: [-120, -260] }, blase: { mg: [-60, -260], md: [60, -260] }, surpris: { mg: [-120, -420], pg: -1 }, triste: { mg: [-100, -180] }, sourire: { mg: [-104, -190] } };
const RENDUS = {
  accroche(t, lt, T) {
    const a = T(M.mois[0]) - .12, b = T(M.mois[1]) - .12, d = T('amour') - .5, sa = (x) => 60 * Math.abs(Math.sin(cl((t - x) / .35) * Math.PI));
    return `<rect x="-100" y="-100" width="640" height="2120" fill="${M.coul[0][0]}"/><rect x="540" y="-100" width="640" height="2120" fill="${M.coul[1][0]}"/>` + rayons(t * 3, 540, 950, '#ffffff14') + R(534, -100, 12, 2120, 0, '#fff4dc')
      + perso(t, { look: 'A', x: 285, y: 1395, e: 1.2, saut: t > a && t < a + .35 ? sa(a) : 0, exp: t > d ? 'malin' : t > a && t < b ? 'joie' : 'sourire', regard: [t > d ? 1 : 0, 0], ...(t > a && t < b ? { mg: [-150, -500], pg: -1 } : {}) })
      + perso(t, { look: 'B', x: 795, y: 1395, e: 1.2, dec: 2, saut: t > b && t < b + .35 ? sa(b) : 0, exp: t > d ? 'blase' : t > b ? 'joie' : 'sourire', regard: [t > d ? -1 : 0, 0], ...(t > b && t < d ? { md: [150, -500], pd: 1 } : {}) })
      + grand(M.signe, 290, 1 + .03 * Math.sin(t * 6), '#ffd23f', 190)
      + etiquette(285, 470, M.mois[0], 1 + .16 * Math.sin(cl((t - a) / .3) * Math.PI), '#fff', '#2a1a40', 74, -3) + etiquette(795, 470, M.mois[1], 1 + .16 * Math.sin(cl((t - b) / .3) * Math.PI), '#fff', '#2a1a40', 74, 3)
      + (t > d ? G(540, 592, saute((t - d) * 1.7), -2, R(-430, -52, 860, 104, 30, '#1a1033') + tx('Pas la même personne en amour', 0, 17, 47, '#ffe3a0')) : '') + VIG;
  },
  commun(t, lt, T, s) {
    const m = T(s.mot) - .1, v = t > m;
    return fond('#2b1d63') + rayons(t * 2, 540, 1000, '#36267a') + `<ellipse cx="540" cy="1400" rx="620" ry="70" fill="#120a26" opacity=".3"/>` + perso(t, { look: 'A', x: 300, y: 1395, e: 1.22, exp: v ? 'surpris' : 'blase', regard: [v ? .8 : -.6, 0], mg: v ? [-120, -420] : [-60, -260], md: v ? [104, -190] : [60, -260], pg: v ? -1 : 1 }) + perso(t, { look: 'B', x: 780, y: 1395, e: 1.22, dec: 2, exp: v ? 'surpris' : 'blase', regard: [v ? -.8 : .6, 0], md: v ? [120, -420] : [60, -260], mg: v ? [-104, -190] : [-60, -260], pd: v ? 1 : -1 })
      + etiquette(540, 330, 'Leur point commun', 1, '#fff4dc', '#2a1a40', 54) + grand(s.titre, 500, .85 + .15 * saute((t - m) * 1.6), v ? '#ffd23f' : '#fff') + VIG;
  },
  // Une scène sur deux est en miroir (personnage à droite), sinon l'image se répète.
  solo(t, lt, T, s) {
    const d = T(s.mot) - .1, k = saute((t - d) * 1.6), ap = t > d + .35, e = ap ? s.exp2 : s.exp, g = ['liste', 'message'].includes(s.acc[0]) ? saute((lt - .1) * 1.8) : k, m = s.id[1] % 2, p = POSES[e], v = (q) => q && [-q[0], q[1]];
    return fondQui(t, s.qui) + perso(t, { look: 'AB'[s.qui], x: m ? 800 : 280, y: 1395, e: 1.32, dec: s.qui * 2, exp: e, regard: [(t > d ? .8 : .1) * (m ? -1 : 1), 0], saut: ap ? 0 : 50 * Math.sin(cl((t - d) / .35) * Math.PI), ...(m ? { md: v(p.mg), ...(p.md ? { mg: v(p.md) } : {}), ...(p.pg ? { pd: 1 } : {}) } : p) })
      + `<g transform="translate(${m ? -428 : 0} 0)">` + ACCESSOIRES[s.acc[0]](t, g, s.acc.slice(1), d, T, m) + '</g>' + cadeau() + etiquette(540, 305, nomMois(s.qui), 1, '#fff', '#2a1a40', 50) + grand(s.titre, 455, .85 + .15 * saute((lt + .05) * 1.8)) + VIG;
  },
  relance(t, lt, T) {
    const n = T('maintenant') - .1, z = ease((t - n) / .4), e = saute((t - T('envoie') + .1) * 1.7);
    return fondQui(t, 0) + `<g transform="translate(${mix(1300, 0, z)} 0)">` + R(-20, -100, 1400, 2120, 0, M.coul[1][0]) + '</g>' + perso(t, { look: 'A', x: mix(290, -400, z), y: 1395, e: 1.32, exp: 'malin', mg: [-120, -260], regard: [.8, 0] }) + perso(t, { look: 'B', x: mix(1500, 540, z), y: 1395, e: 1.32, dec: 2, exp: 'joie', mg: [-150, -430], pg: -1 })
      + (z < 1 ? `<g transform="translate(${-1000 * z} 0)">` + bulle(735, 760, 500, 230, ['Envoie-lui', 'la vidéo'], e, -150, 170, '#fff', '#2a1a40', 66, 2) + '</g>' : '') + cadeau() + (z > .5 ? grand(nomMois(1), 400, .85 + .15 * saute((t - n - .2) * 1.6), '#ffd23f') : grand('Tu en connais un ?', 400, 1)) + VIG;
  },
  vrai(t, lt, T, s) {
    const m = T(s.mot) - .1, v = t > m, z = ease((t - m) / .4);
    return `<rect x="-100" y="-100" width="640" height="2120" fill="${M.coul[0][0]}"/><rect x="540" y="-100" width="640" height="2120" fill="${M.coul[1][0]}"/>` + rayons(t * 2, 540, 950, '#ffffff14') + perso(t, { look: 'A', x: mix(270, 345, z), y: 1395, e: 1.22, exp: v ? 'joie' : 'sourire', regard: [.7, 0], md: v ? [150, -330] : [104, -190] }) + perso(t, { look: 'B', x: mix(810, 735, z), y: 1395, e: 1.22, dec: 2, exp: v ? 'joie' : 'sourire', regard: [-.7, 0], mg: v ? [-150, -330] : [-104, -190] })
      + (v ? coeur(540, 640 + Math.sin(t * 5) * 14, 3 * z, '#ff5f78') : '') + cadeau() + etiquette(540, 305, 'Leur vrai point commun', 1, '#fff4dc', '#2a1a40', 50) + grand(s.titre, 455, .85 + .15 * saute((t - T('commun')) * 1.6), '#ffd23f') + VIG;
  },
  // La même promesse que l'accueil du site : on montre la carte, jamais un mois, parce qu'il dépend de la date de naissance.
  offre(t, lt, T) {
    const n = T('naissance') - .5, o = T('offert') - .1, l = T('lien') - .1, i = Math.floor(t * 9) % 12, MO = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre'], ap = G(540, 850, 1 + .025 * Math.sin(t * 5), -1, bord(R(-370, -420, 740, 800, 54, '#fff4dc')) + tx("Ton mois de l'amour", 0, -300, 68, '#2a1a40', { k: 't' }) + tx('en 2027', 0, -215, 72, '#d6374f', { k: 'i' })
      + R(-280, -160, 560, 170, 30, '#2b1d63') + tx(t < n ? MO[i] : '? ? ?', 0, -46, 88, '#ffd23f', { k: 't' }) + G(0, 95, saute((t - n) * 1.7), 0, R(-280, -50, 560, 100, 24, '#fff') + tx('Ta date de naissance', 0, 15, 48, '#2a1a40')) + G(0, 265, 1 + .07 * Math.sin(cl((t - o) / .35) * Math.PI), 0, R(-280, -70, 560, 140, 70, t > o ? '#1f8f6a' : '#d6374f') + tx(t > o ? "C'est offert" : 'Découvrir', 0, 22, 68, '#fff')));
    return fond('#2b1d63') + etoiles(t, 60, 1900) + ap + grand(t > l ? 'Lien en bio' : 'Et en 2027 ?', 330, t > l ? .8 + .2 * saute((t - l) * 1.7) : 1, '#ffd23f', 150) + (t > l ? G(540, 1345, saute((t - l) * 1.7), 0, tx('ton2027.app', 0, 0, 84, '#fff4dc', { k: 't', p: OMB })) : '') + VIG;
  },
  question(t, lt, T) {
    const b = T(M.mois[1]) - .1, d = T('commentaire') - .6;
    return `<rect x="-100" y="-100" width="640" height="2120" fill="${M.coul[0][0]}"/><rect x="540" y="-100" width="640" height="2120" fill="${M.coul[1][0]}"/>` + rayons(t * 3, 540, 950, '#ffffff14') + R(534, -100, 12, 2120, 0, '#fff4dc') + perso(t, { look: 'A', x: 285, y: 1395, e: 1.2, exp: 'joie', mg: [-150, -500 + Math.sin(t * 11) * 20], pg: -1 }) + perso(t, { look: 'B', x: 795, y: 1395, e: 1.2, dec: 2, exp: 'joie', md: [150, -500 + Math.cos(t * 11) * 20], pd: 1 })
      + cadeau() + grand(M.mois[0] + ' ou ' + M.mois[1] + ' ?', 350, 1, '#ffd23f', 130) + bulle(540, 520, 640, 120, ['Dis-le en commentaire'], saute((t - d) * 1.7), 0, 100, '#fff', '#2a1a40', 54) + VIG;
  },
};
