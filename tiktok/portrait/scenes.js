// Une image par phrase. Chaque scène reçoit t (temps), lt (temps depuis son début) et T('mot') : l'instant où ce mot est dit.
const DEFS = `<defs>
<radialGradient id="nuit" cx=".5" cy=".35" r=".9"><stop offset="0" stop-color="#4a3a94"/><stop offset=".6" stop-color="#271b5c"/><stop offset="1" stop-color="#150e35"/></radialGradient>
<radialGradient id="halo"><stop offset="0" stop-color="#ffe3a0" stop-opacity=".75"/><stop offset="1" stop-color="#ffe3a0" stop-opacity="0"/></radialGradient>
<radialGradient id="vig" cx=".5" cy=".45" r=".75"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#12062b" stop-opacity=".45"/></radialGradient>
<filter id="om" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="12" stdDeviation="8" flood-color="#120a26" flood-opacity=".35"/></filter></defs>`;
const VIG = '<rect x="-60" y="-60" width="1200" height="2040" fill="url(#vig)"/>';
const fond = (c) => `<rect x="-100" y="-100" width="1280" height="2120" fill="${c}"/>`;
const R = (x, y, w, h, r, c, plus = '') => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${c}" ${plus}/>`;
const C = (x, y, r, c, plus = '') => `<circle cx="${x}" cy="${y}" r="${r}" fill="${c}" ${plus}/>`;
const alea = (i) => { const x = Math.sin(i * 127.1 + 3.7) * 43758.5453; return x - Math.floor(x); };
const G = (x, y, k, rot, s) => k <= 0.001 ? '' : `<g transform="translate(${x} ${y}) rotate(${rot}) scale(${k})">${s}</g>`;
const tx = (s, x, y, t, c = '#fff', o = {}) => `<text x="${x}" y="${y}" font-size="${t}" fill="${c}" text-anchor="${o.a || 'middle'}" class="${o.k || ''}" ${o.p || ''}>${s}</text>`;
function etoiles(t, n, h, y0 = 0) { let s = ''; for (let i = 0; i < n; i++) s += C(alea(i) * 1080, y0 + alea(i + 99) * h, 1.5 + alea(i + 7) * 3.5, '#ffe9bd', `opacity="${.35 + .55 * Math.abs(Math.sin(t * 1.3 + i))}"`); return s; }
const lune = (x, y, r) => `${C(x, y, r * 2.4, 'url(#halo)')}<path d="M${x + r * .35} ${y - r} A${r} ${r} 0 1 0 ${x + r} ${y + r * .45} A${r * .85} ${r * .85} 0 0 1 ${x + r * .35} ${y - r}z" fill="#ffe3a0"/>`;
// Bulle : la pointe va vers (px, py), relatif au centre.
function bulle(x, y, w, h, lignes, k, px, py, c = '#fff', ct = '#2a1a40', taille = 44, rot = 0) {
  const n = Math.hypot(px, py), ux = -py / n * 24, uy = px / n * 24;
  return G(x, y, k, rot, `<g filter="url(#om)"><path d="M${ux} ${uy} L${px} ${py} L${-ux} ${-uy}z" fill="${c}"/>${R(-w / 2, -h / 2, w, h, Math.min(h / 2, 46), c)}</g>` + lignes.map((l, i) => tx(l, 0, (i - (lignes.length - 1) / 2) * taille * 1.12 + taille * .35, taille, ct)).join(''));
}
const etiquette = (x, y, s, k, c = '#fff', ct = '#2a1a40', taille = 50, rot = 0) => { const w = s.length * taille * .64 + 50; return G(x, y, k, rot, `<g filter="url(#om)">${R(-w / 2, -taille * .8, w, taille * 1.6, 18, c)}</g>` + tx(s, 0, taille * .35, taille, ct)); };
const coeur = (x, y, e, c, rot = 0) => G(x, y, e, rot, `<path d="M0 34 C-70 -10 -46 -58 -14 -46 Q-4 -42 0 -30 Q4 -42 14 -46 C46 -58 70 -10 0 34z" fill="${c}"/>`);
const immeubles = (y, c, f, t, g = 0) => { let s = '', x = -80; for (let i = 0; x < 1160; i++) { const w = 130 + alea(i + g) * 110, h = 150 + alea(i + g + 5) * 230; s += `<path d="M${x} ${y} v${-h} l22 -44 h${w - 44} l22 44 v${h}z" fill="${c}"/>` + R(x + w * .6, y - h - 84, 26, 60, 3, c); for (let a = 0; a < 2; a++) for (let b = 0; b < Math.floor(h / 80); b++) s += R(x + 26 + a * (w / 2 - 10), y - h + 20 + b * 78, 32, 46, 5, f, `opacity="${alea(i * 9 + a * 3 + b + g) > .45 ? .9 : .13}"`); x += w + 6; } return s; };
const canape = (x, y, c, c2, L = 940) => `<ellipse cx="${x}" cy="${y + 92}" rx="${L / 2}" ry="22" fill="#120a26" opacity=".35"/>${R(x - L / 2 + 40, y - 330, L - 80, 330, 60, c2)}${R(x - L / 2 + 60, y + 50, 34, 44, 8, '#4a2b1c')}${R(x + L / 2 - 94, y + 50, 34, 44, 8, '#4a2b1c')}`;
const canapeAvant = (x, y, c, c2, L = 940) => `${R(x - L / 2 + 40, y - 100, L - 80, 160, 34, c)}${R(x - L / 2, y - 210, 110, 272, 50, c)}${R(x + L / 2 - 110, y - 210, 110, 272, 50, c)}<path d="M${x - 140} ${y - 92} v90 M${x + 140} ${y - 92} v90" stroke="${c2}" stroke-width="6" opacity=".6"/>`;
const telephone = (w, h, dedans, ecran = '#fdf3df') => `<g filter="url(#om)">${R(-w / 2, -h / 2, w, h, 54, '#1c1433')}</g>${R(-w / 2 + 16, -h / 2 + 16, w - 32, h - 32, 42, ecran)}${R(-60, -h / 2 + 30, 120, 26, 13, '#1c1433')}${dedans}`;

function salon(t) {
  return fond('#3b2a6e') + `<g opacity=".25">${[0, 1, 2, 3, 4, 5, 6, 7, 8].map(i => R(i * 140 - 40, -100, 70, 1400, 0, '#4b378a')).join('')}</g>`
    + R(120, 545, 330, 400, 24, '#ffe3a0') + R(138, 563, 294, 364, 14, '#1b1346') + `<svg x="138" y="563" width="294" height="364" viewBox="0 0 1080 1340">${etoiles(t, 34, 1300)}${lune(700, 420, 150)}</svg>` + R(278, 563, 14, 364, 0, '#ffe3a0') + R(138, 740, 294, 14, 0, '#ffe3a0')
    + R(690, 600, 250, 190, 14, '#f2b430') + R(706, 616, 218, 158, 8, '#ef6a5b') + coeur(815, 700, 1.1, '#fff4dc')
    + fondSol('#22164a', 1290) + `<ellipse cx="540" cy="1390" rx="500" ry="62" fill="#ef6a5b" opacity=".55"/><ellipse cx="540" cy="1390" rx="420" ry="46" fill="none" stroke="#ffe3a0" stroke-width="6" stroke-dasharray="22 18" opacity=".6"/>`;
}
const fondSol = (c, y) => R(-100, y, 1280, 900, 0, c);
function trio(t, kAutre, exps, regs, parle = '') {
  const b = 1330;
  return canape(540, b, '#2f9c8f', '#23786f') + `<clipPath id="derriere"><rect x="0" y="0" width="1080" height="${b - 60}"/></clipPath><g clip-path="url(#derriere)">` + perso(t, { look: 'reveur', x: 818, y: b + 112 + (1 - kAutre) * 380, e: 1, assis: 1, ombre: 0, dec: 2, exp: exps[2], regard: regs[2], parle: parle === 'reveur', md: kAutre > .5 ? [165, -500 + Math.sin(t * 11) * 22] : [100, -200], pd: 1 }) + '</g>'
    + canapeAvant(540, b, '#2f9c8f', '#23786f') + perso(t, { look: 'toi', x: 262, y: b + 74, assis: 1, ombre: 0, exp: exps[0], regard: regs[0], mg: [-70, -200], md: [66, -205] })
    + perso(t, { look: 'bavard', x: 540, y: b + 74, assis: 1, ombre: 0, dec: 1, exp: exps[1], regard: regs[1], parle: parle === 'bavard', mg: [-170, -330], md: [70, -205] });
}
const SCENES = {
  // Accroche : il change de tête à chaque demi-seconde, puis se dédouble quand on dit le nom du signe.
  signe(t, lt, T) {
    const g = T('gémeaux') - .1, d = t > g, i = Math.floor(lt / .5), k = lt % .5, a = i % 2 === 0, u = doux((t - g) / .25), sa = Math.sin(cl(k / .32) * Math.PI) * 90;
    const pose = [{ mg: [-180, -520], md: [180, -520], pg: -1, pd: 1, exp: 'joie' }, { mg: [-90, -330], md: [150, -450], pd: 1, exp: 'surpris' }, { mg: [-170, -300], md: [170, -540], pg: 1, pd: 1, exp: 'malin' }, { mg: [-150, -470], md: [90, -300], pg: -1, exp: 'joie' }][i % 4];
    const f = d ? `<rect x="-100" y="-100" width="640" height="2120" fill="#4159c9"/><rect x="540" y="-100" width="640" height="2120" fill="#f2b430"/>` + rayons(t * 3, 540, 900, '#ffffff22') : fond(a ? '#4159c9' : '#f2b430') + rayons(t * 5, 540, 900, a ? '#5068d8' : '#ffc95a');
    const p = d ? perso(t, { look: 'bavard', x: mix(540, 285, u), y: 1395, e: 1.25, exp: 'joie', mg: [-175, -500 + Math.sin(t * 12) * 20], md: [90, -200], pg: -1 }) + perso(t, { look: 'reveur', x: mix(540, 795, u), y: 1395, e: 1.25, dec: 2, exp: 'joie', md: [175, -500 + Math.cos(t * 12) * 20], mg: [-90, -200], pd: 1 })
      : perso(t, { look: a ? 'bavard' : 'reveur', x: 540, y: 1395, e: 1.22, saut: sa, rot: Math.sin(k * 9) * (a ? 5 : -5), ...pose });
    const c = 'stroke="#1a1033" stroke-width="20" paint-order="stroke" stroke-linejoin="round"';
    return f + p + tx('Le signe le plus', 540, 185, 80, '#fff4dc', { k: 't', p: c }) + G(540, 335, 1 + .1 * Math.abs(Math.sin(lt * 6)) * (d ? 0 : 1), Math.sin(lt * 9) * (d ? 0 : 2), tx('imprévisible', 0, 0, 142, '#ffd23f', { k: 'i', p: c })) + (d ? G(540, 480, saute((t - g) * 1.7), -3, tx('en amour', 0, 0, 84, '#fff4dc', { k: 't', p: c })) : tx('en amour', 540, 440, 70, '#fff4dc', { k: 't', p: c })) + VIG;
  },
  ecoute(t, lt, T) {
    const m = T('aimes') - .15, e = T('écoute') - .12;
    if (t < m) return fond('#2f9c8f') + rayons(t * 2, 540, 1000, '#3bad9f') + perso(t, { look: 'bavard', x: 540, y: 1800, e: mix(1.5, 2, ease(lt / .35)), exp: 'surpris', md: [60, -330], mg: [-100, -200], pd: 1 }) + etiquette(540, 330, "T'ES GÉMEAUX ?", saute(lt * 1.8), '#ffd23f', '#2a1a40', 86, -3) + VIG;
    if (t < e) return fond('#7a2fa0') + rayons(t * 2, 540, 1000, '#8a3bb3') + [0, 1, 2, 3, 4, 5].map(i => coeur(110 + i * 172, 640 + Math.sin(t * 5 + i * 2) * 60, 1 + (i % 3) * .35, '#ef6a5b', Math.sin(t * 3 + i) * 14)).join('') + perso(t, { look: 'toi', x: 540, y: 1800, e: mix(1.5, 2, ease((t - m) / .35)), exp: 'joie', mg: [-50, -330], md: [50, -330], pg: -1, pd: 1 }) + etiquette(540, 330, "T'EN AIMES UN ?", saute((t - m) * 1.8), '#ef6a5b', '#fff', 86, 3) + VIG;
    return fond('#271b5c') + rayons(t * 2, 540, 1000, '#33246f') + perso(t, { look: 'toi', x: 290, y: 1700, e: 1.6, exp: 'surpris', regard: [.7, 0], md: [130, -480], pd: 1 }) + perso(t, { look: 'bavard', x: 800, y: 1700, e: 1.6, exp: 'surpris', regard: [-.7, 0], mg: [-130, -480], pg: -1 }) + bulle(540, 380, 720, 190, ['Écoute bien.'], saute((t - e) * 1.9), 0, 170, '#fff4dc', '#2a1a40', 104, -2) + VIG;
  },
  trois(t, lt, T) {
    const k = saute((t - T('trois') + .1) * 1.5);
    return salon(t) + trio(t, k, [k > .5 ? 'surpris' : 'sourire', 'joie', 'joie'], [[k > .5 ? 1 : .6, 0], [-.6, 0], [0, 0]])
      + tx('Avec lui,', 540, 290, 90, '#fff4dc', { k: 't' }) + G(540, 440, 1 + .12 * Math.max(0, Math.sin((t - T('trois')) * 9) * Math.exp(-(t - T('trois')) * 4) * (t > T('trois'))), 0, tx('vous êtes trois.', 0, 0, 118, '#ffd23f', { k: 'i' })) + VIG;
  },
  autre(t, lt, T) {
    const a = saute((t - T('toi')) * 1.6), b = saute((t - T('lui…')) * 1.6), c = saute((t - T("l'autre")) * 1.6);
    return `<g transform="translate(540 1050) scale(1.12) translate(-540 -1050)">` + salon(t) + trio(t, 1, [t > T("l'autre") ? 'blase' : 'sourire', 'sourire', c > .4 ? 'joie' : 'malin'], [[t > T("l'autre") ? 0 : 1, 0], [-.4, 0], [c > .4 ? 0 : -1, 0]]) + '</g>'
      + etiquette(228, 560, 'TOI', a, '#ef6a5b', '#fff', 58, -5) + etiquette(530, 455, 'LUI', b, '#ffd23f', '#2a1a40', 58, 3) + etiquette(790, 590, "L'AUTRE LUI", c, '#5f7bf0', '#fff', 52, 5) + VIG;
  },
  messages(t, lt, T) {
    const n = Math.round(mix(1, 40, doux((t - T('t\'envoie')) / 1.5))), M_ = ['Coucou', 'Tu dors ?', 'Regarde ce chien', 'Attends', 'Non mais attends', 'J\'ai une idée', 'Oublie', 'Non en fait si', 'On mange quoi ?', 'T\'as vu ??', 'Je t\'appelle', 'Laisse, je t\'écris', 'Coucou (bis)', 'Haha', 'Et sinon ?', 'Ça va toi ?'];
    let s = ''; const dec = Math.max(0, lt * 5.2 - 4); for (let i = 0; i < 16; i++) { const k = saute((lt * 5.2 - i) * .5), y = 500 - 0 + (i - dec) * 104; if (y > -30 && y < 780) s += G(-20 + (i % 3) * 14, y - 330, k, 0, R(-215, -42, 60 + M_[i].length * 24, 84, 40, '#f2b430') + tx(M_[i], -185, 15, 42, '#2a1a40', { a: 'start' })); }
    return fond('#ffcf5c') + rayons(t, 380, 800, '#ffdc85') + `<clipPath id="ec"><rect x="-274" y="-440" width="548" height="880" rx="42"/></clipPath>` + G(380, 850, 1, -4, telephone(580, 920, `<g clip-path="url(#ec)">${s}</g>` + R(-274, -440, 548, 110, 42, '#fff') + C(-200, -384, 34, '#c98a5e') + `<path d="M-234 -390 q34 -50 68 0z" fill="#33211c"/>` + tx('Gémeaux n°1', -148, -370, 40, '#2a1a40', { a: 'start' })))
      + perso(t, { look: 'bavard', x: 845, y: 1390, e: 1.12, exp: 'joie', regard: [-.8, .4], mg: [-70 + Math.sin(t * 30) * 5, -330], md: [30 + Math.cos(t * 34) * 5, -330], pg: -1, pd: 1, devant: G(-18, -355, 1, 0, R(-40, -66, 80, 130, 14, '#1c1433')) })
      + G(800, 410, 1 + .08 * Math.abs(Math.sin(t * 16)) * (n < 40), 6, `<g filter="url(#om)">${C(0, 0, 128, '#e8433f')}</g>` + tx(n, 0, 48, 140)) + tx('11:58', 800, 610, 54, '#8a5a00') + VIG;
  },
  vu(t, lt, T) {
    const a = saute((t - T('lu')) * 1.6), p = T('répondu'), d = T('dans');
    return fond('#3c4fb8') + etoiles(t, 40, 900) + lune(890, 330, 70) + fondSol('#2a3787', 1330) + perso(t, { look: 'reveur', x: 730, y: 1390, e: 1.22, exp: t > d ? 'joie' : 'sourire', regard: [-.4, t > p ? -1 : .7], mg: [-86, -300], md: [70, -200], pg: -1, tete: t > p ? -5 : 0, devant: G(-106, -330, 1, -10, R(-40, -66, 80, 130, 14, '#1c1433') + R(-32, -56, 64, 110, 8, '#a9bcff')) })
      + G(262, 1000, 1, -5, telephone(400, 620, R(-120, -170, 290, 90, 40, '#ef6a5b') + tx('On se voit ce soir ?', 25, -113, 29) + G(78, -36, a, 0, tx('Vu 11:59', 0, 0, 38, '#5f7bf0')) + (t > p - .3 && t < d ? [0, 1, 2].map(i => C(-120 + i * 36, 70 + Math.sin(t * 9 - i) * 8, 12, '#a9a4bd')).join('') : '') + tx(t > d ? '…' : '', -84, 80, 60, '#a9a4bd')))
      + [[600, 640, 17], [560, 590, 27]].map(([x, y, r], i) => C(x, y, r * saute((t - p) * 2 - i * .3), '#fff')).join('')
      + G(430, 420, saute((t - d + .1) * 1.4), -2, `<g filter="url(#om)">${[[-230, 20, 95], [-110, -50, 120], [50, -65, 130], [200, -10, 110], [100, 60, 110], [-90, 60, 115]].map(([x, y, r]) => C(x, y, r, '#fff')).join('')}</g>` + tx('Oh oui, trop bien !', -5, -14, 54, '#2a1a40') + tx('J\'ai hâte de te voir', -5, 52, 46, '#5f7bf0')) + VIG;
  },
  visages(t, lt, T) {
    const m = doux((t - T('deux') + .1) / .3);
    return fond('#ef8f6b') + C(540, 760, 420, '#f7b58c') + immeubles(1180, '#c4574f', '#ffe3a0', t) + fondSol('#8c3a4c', 1180)
      + perso(t, { look: 'bavard', x: 540, y: 1240, e: 1.12, exp: m > .5 ? 'malin' : 'surpris', regard: [m > .5 ? -.7 : 0, 0], md: [mix(120, 172, m), mix(-200, -430, m)], pd: -1 })
      + G(760, 745, m, 10, `<path d="M0 60 V190" stroke="#4a2b1c" stroke-width="16" stroke-linecap="round"/><g transform="translate(0 520) scale(1)"><path d="M-108 -530 C-108 -622 108 -622 108 -530 C108 -450 62 -420 0 -420 C-62 -420 -108 -450 -108 -530z" fill="#c98a5e"/>${visage(LOOKS.reveur, { exp: 'joie' }, 1)}${cheveux(LOOKS.reveur, 1)}</g>`)
      + commere(t, 140, 1560, 1, 0) + commere(t, 950, 1580, -1, 2) + commere(t, 545, 1690, 1, 4)
      + bulle(215, 960, 330, 120, ['Pssst…'], saute((lt - .1) * 1.7), -30, 200, '#fff', '#2a1a40', 60, -5) + bulle(845, 1085, 390, 130, ['Il est faux !'], saute((t - T('deux')) * 1.7), 60, 170, '#fff', '#2a1a40', 56, 4) + VIG;
  },
  cerveaux(t, lt, T) {
    const n = t > T('non'), c = T('deux'), d = T('coupent');
    const cerv = (x, k, col, e) => G(x, 500, k, Math.sin(t * 7 + x) * 4, `<g filter="url(#om)"><path d="M0 -84 C-40 -112 -92 -84 -92 -40 C-128 -20 -120 40 -82 50 C-70 88 -20 88 0 66 C20 88 70 88 82 50 C120 40 128 -20 92 -40 C92 -84 40 -112 0 -84z" fill="${col}"/></g><path d="M0 -80 V62 M-60 -48 q30 4 26 34 M-84 8 q34 -8 44 22 M60 -48 q-30 4 -26 34 M84 8 q-34 -8 -44 22" stroke="${e}" stroke-width="9" fill="none" stroke-linecap="round"/>`);
    return `<rect x="-100" y="-100" width="640" height="2120" fill="#4159c9"/><rect x="540" y="-100" width="640" height="2120" fill="#f2b430"/>` + `<path d="M560 -100 L520 420 L580 900 L520 1400 L560 2020" stroke="#fff" stroke-width="14" fill="none"/>`
      + perso(t, { look: 'bavard', x: 262, y: 1620, e: 1.45, exp: 'malin', regard: [1, 0], parle: t > T('ils'), md: [90, -370 + Math.sin(t * 12) * 20], pd: 1, tete: 3, mg: [-90, -200] }) + perso(t, { look: 'reveur', x: 818, y: 1620, e: 1.45, dec: 2, exp: 'malin', regard: [-1, 0], parle: t > T('se'), mg: [-90, -380 + Math.cos(t * 12) * 20], pg: -1, tete: -3, md: [90, -200] })
      + cerv(262, saute((t - c) * 1.6), '#ff9db0', '#d9627c') + cerv(818, saute((t - c - .16) * 1.6), '#ff9db0', '#d9627c')
      + (t < c ? G(540, 380, saute((t - T('non')) * 1.8), -4, `<g filter="url(#om)">${R(-240, -95, 480, 190, 30, '#e8433f')}</g>` + tx('MAIS NON !', 0, 26, 78)) : '')
      + bulle(300, 265, 480, 130, ['Donc moi je dis q…'], saute((t - T('ils')) * 1.8), -20, 90, '#fff', '#2a1a40', 50, -4) + bulle(740, 370 - 60, 500, 130, ['Attends, attends !'], saute((t - d) * 1.8), 30, 100, '#1c1433', '#ffd23f', 52, 4) + VIG;
  },
  histoire(t, lt, T) {
    const b = (x, y, s, i, k, c, ct) => bulle(x, y, s.length * 27 + 90, 112, [s], k, 80 - i * 20, 90, c, ct, 48, (i % 2 ? 3 : -3)), o = T('trois');
    return fond('#7c2f4d') + `<g opacity=".18">${[0, 1, 2, 3, 4, 5].map(i => R(i * 200 - 20, -100, 100, 1400, 0, '#fff')).join('')}</g>` + C(540, 60, 520, 'url(#halo)') + `<path d="M540 -100 V120" stroke="#1c1433" stroke-width="8"/><path d="M440 190 Q450 110 540 110 Q630 110 640 190z" fill="#ffd23f"/>` + fondSol('#4c1b3a', 1330)
      + perso(t, { look: 'toi', x: 250, y: 1430, e: 1.15, exp: t > o + .3 ? 'surpris' : 'sourire', regard: [.9, t > o ? -.8 : 0], md: [60, -260], mg: [-80, -200], pd: 1 }) + perso(t, { look: 'bavard', x: 810, y: 1430, e: 1.15, exp: 'joie', parle: 1, regard: [-.8, 0], mg: [-150 + Math.sin(t * 9) * 26, -470 + Math.cos(t * 8) * 26], md: [150 + Math.sin(t * 8) * 20, -480 + Math.cos(t * 9) * 26], pg: -1, pd: 1 })
      + `<ellipse cx="540" cy="1205" rx="420" ry="54" fill="#fff4dc"/><path d="M120 1205 Q110 1360 150 1400 Q540 1460 930 1400 Q970 1360 960 1205 Q900 1262 540 1262 Q180 1262 120 1205z" fill="#ef6a5b"/>` + assiette(330, 1190) + assiette(730, 1190) + `<path d="M535 1190 v-60" stroke="#fff" stroke-width="22"/><path d="M535 1118 q-18 -22 0 -46 q18 24 0 46" fill="#ffd23f" transform="rotate(${Math.sin(t * 9) * 5} 535 1118)"/>`
      + b(600, 640, 'Donc hier je…', 0, saute((t - T('commence')) * 1.7), '#fff', '#2a1a40') + b(330, 500, 'Ah, avant ça !', 1, saute((t - T('ouvre')) * 1.8), '#ffd23f', '#2a1a40') + b(690, 370, 'Tu connais Inès ?', 2, saute((t - o) * 1.8), '#5f7bf0', '#fff') + b(400, 235, 'Attends, rien à voir', 3, saute((t - T('autres')) * 1.9), '#2f9c8f', '#fff') + VIG;
  },
  retombe(t, lt, T) {
    const f = T('pieds'), p = cl((t - T('et') + .1) / (f - T('et') + .1)), x = mix(130, 540, p), h = Math.sin(p * Math.PI) * 560 + (1 - p) * 200, k = saute((t - f) * 1.8);
    return fond('url(#nuit)') + etoiles(t, 50, 1100) + `<path d="M540 -60 L180 1390 H900z" fill="#ffe3a0" opacity=".16"/>` + fondSol('#5b2a6b', 1340) + `<ellipse cx="540" cy="1380" rx="400" ry="66" fill="#ffd23f"/><ellipse cx="540" cy="1372" rx="360" ry="52" fill="#ef6a5b"/>`
      + `<path d="M${Array.from({ length: 25 }, (_, i) => i / 24).filter(q => q <= p).map(q => `${mix(130, 540, q)} ${1055 - Math.sin(q * Math.PI) * 560 - (1 - q) * 200}`).join(' L')}" fill="none" stroke="#ffe3a0" stroke-width="7" stroke-dasharray="4 26" stroke-linecap="round" opacity=".55"/>`
      + (k > 0 ? rayonsCourts(540, 1370, t - f) : '')
      + (p < 1 ? `<g transform="translate(${x} ${1385 - h - 330}) rotate(${p * 720}) translate(0 330)">${perso(t, { look: 'bavard', x: 0, y: 0, e: 1.05, ombre: 0, exp: 'surpris', mg: [-190, -520], md: [190, -520], ecart: 40 })}</g>` : perso(t, { look: 'bavard', x: 540, y: 1385, e: 1.05 * (1 + .1 * Math.sin((t - f) * 14) * Math.exp(-(t - f) * 6)), exp: 'joie', mg: [-180, -560], md: [180, -560], pg: 1, ecart: 26 }))
      + [[190, '10'], [890, '10']].map(([x, n], i) => G(x, 800, saute((t - f - .12 - i * .1) * 1.8), i ? 8 : -8, `<path d="M0 60 V240" stroke="#4a2b1c" stroke-width="18"/><g filter="url(#om)">${R(-105, -95, 210, 190, 24, '#fff4dc')}</g>` + tx(n, 0, 46, 130, '#e8433f'))).join('') + VIG;
  },
  avis(t, lt, T) {
    const r = T('resto'), f = T('film'), c = T('couleur'), cols = ['#2f9c8f', '#ef6a5b', '#f2b430', '#b36be0', '#5f7bf0'], i = t < c ? 0 : Math.floor((t - c) / .28) % 5, col = cols[i];
    const carte = (x, t0, titre, opts, rot) => { const j = Math.min(opts.length - 1, Math.max(0, Math.floor((t - t0) / .3))), ph = ((t - t0) / .3) % 1, tour = j < opts.length - 1 || ph < .5 ? Math.abs(Math.cos(ph * Math.PI * .5)) : 1; return G(x, 530, saute((t - t0 + .25) * 1.6), rot, `<g filter="url(#om)">${R(-215, -180, 430, 360, 34, '#fff4dc')}</g>` + tx(titre, 0, -112, 46, '#a08a78') + `<g transform="scale(${j < opts.length - 1 ? mix(.6, 1, tour) : 1} 1)">${tx(opts[j], 0, 40, 74, '#2a1a40')}</g>` + tx(j ? 'ou pas' : '', 0, 125, 44, '#e8433f', { k: 'i' })); };
    return fond('#c9e8d8') + `<g opacity=".5">${Array.from({ length: 40 }, (_, i) => C((i % 8) * 150 + (Math.floor(i / 8) % 2) * 75, Math.floor(i / 8) * 260 + 60, 12, '#9fd3bd')).join('')}</g>` + fondSol('#e2a96f', 1300)
      + carte(285, r, 'LE RESTO', ['Pizza', 'Sushis', 'Crêpes', 'Pizza'], -4) + carte(785, f, 'LE FILM', ['Polar', 'Comédie', 'Western', 'Polar'], 4)
      + canape(540, 1330, col, 'color-mix(in srgb,' + col + ' 75%,#000)', 900) + perso(t, { look: 'bavard', x: 380, y: 1404, e: 1, assis: 1, ombre: 0, exp: t > c ? 'surpris' : 'malin', regard: [t > c ? 0 : t > f ? .8 : -.5, t > c ? .9 : -.9], md: [185, -455], mg: [-70, -205], pd: 1 }) + perso(t, { look: 'toi', x: 700, y: 1404, e: 1, assis: 1, ombre: 0, exp: 'blase', regard: [-.8, 0], mg: [-66, -205], md: [70, -205] }) + '' + VIG;
  },
  coeur(t, lt, T) {
    const j = T('jamais'), b = 1 + .06 * Math.sin(t * 8);
    return fond('#e8574f') + rayons(t, 540, 860, '#f06a5f') + coeur(540, 900, 9.4 * b * saute(lt * 1.6 + .2), '#ffb3a7') + Array.from({ length: 9 }, (_, i) => coeur(90 + alea(i) * 900, 1500 - ((t * 190 + alea(i + 3) * 1400) % 1500), .45 + alea(i + 8) * .5, '#fff4dc', Math.sin(t * 2 + i) * 15)).join('')
      + perso(t, { look: 'toi', x: 540, y: 1390, e: 1.1, exp: 'joie', mg: [-60, -330], md: [60, -330], pg: -1, pd: 1 }) + perso(t, { look: 'bavard', x: 300, y: 1390, e: 1.1, exp: 'ferme', tete: 9, md: [190, -330], mg: [-80, -200], pd: 1 }) + perso(t, { look: 'reveur', x: 780, y: 1390, e: 1.1, dec: 2, exp: 'ferme', tete: -9, mg: [-190, -300], md: [80, -200], pg: -1 })
      + (t > j - .05 ? G(540, 470, mix(2.1, 1, ease((t - j + .05) / .16)), -7, `${R(-290, -105, 580, 210, 26, '#fff4dc')}${R(-272, -87, 544, 174, 16, 'none', 'stroke="#e8433f" stroke-width="9"')}` + tx('JAMAIS', 0, 45, 128, '#e8433f')) : '') + VIG;
  },
  ennui(t, lt, T) {
    const e = T("s'ennuyer") - .2, g = t > e;
    if (!g) return fond('#ffb7a0') + C(540, 700, 430, '#ffcdb8') + fondSol('#e88a78', 1330) + perso(t, { look: 'bavard', x: 370, y: 1400, e: 1.22, exp: 'sourire', regard: [.6, -.6], md: [150, -420], pd: -1, tete: 4 }) + perso(t, { look: 'toi', x: 800, y: 1400, e: 1.1, exp: 'joie', regard: [-.7, 0], mg: [-150, -400], pg: 1 })
      + `<path d="M553 ${885} Q590 720 575 560" stroke="#7c2f4d" stroke-width="7" fill="none"/>` + coeur(575, 470 + Math.sin(t * 3) * 12, 3, '#e8433f', Math.sin(t * 2) * 5) + etiquette(540, 260, "S'attacher ? Facile.", saute((t - T("s'attacher")) * 1.7), '#fff4dc', '#2a1a40', 60, -2) + VIG;
    const u = t - e; return fond('#8f93a3') + C(735, 330, 165, '#dfe1e8') + C(735, 330, 141, '#fff') + `<path d="M735 330 V226" stroke="#3a3d4a" stroke-width="13" stroke-linecap="round" transform="rotate(${u * 14} 735 330)"/><path d="M735 330 L800 368" stroke="#3a3d4a" stroke-width="16" stroke-linecap="round"/>` + fondSol('#6c6f7a', 1330)
      + perso(t, { look: 'fade', x: 250, y: 1430, e: 1.12, exp: 'blase', parle: 1, regard: [.5, 0], mg: [-80, -200], md: [90, -260], pd: 1 }) + perso(t, { look: 'bavard', x: 800, y: 1445, e: 1.18, exp: 'blase', regard: [0, .7], tete: 14, md: [96, -450], mg: [-90, -230], pd: -1 }) + bulle(285, 560, 440, 170, ['bla bla bla', 'bla bla'], saute(u * 2), -20, 128, '#dfe1e8', '#6c6f7a', 56, -2) + `<ellipse cx="540" cy="1215" rx="400" ry="46" fill="#c9ccd6"/><path d="M140 1215 Q130 1420 180 1440 H900 Q950 1420 940 1215 Q880 1262 540 1262 Q200 1262 140 1215z" fill="#a9acb6"/>` + [0, 1, 2].map(i => tx('z', 930 + i * 34, 640 - i * 62 - ((u * 40) % 30), 60 + i * 18, '#fff', { p: `opacity="${cl(u * 2 - i * .4)}"` })).join('') + VIG;
  },
  metro(t, lt, T) {
    const m = T('dernier'), tr = Math.pow(cl((t - m) / 1.1), 2) * 2300;
    let carreaux = ''; for (let y = 0; y < 11; y++) carreaux += `<path d="M-60 ${y * 70 + 180} H1140" stroke="#dcd3c2" stroke-width="4"/>`; for (let x = 0; x < 10; x++) carreaux += `<path d="M${x * 130} 180 V950" stroke="#dcd3c2" stroke-width="4"/>`;
    const wagon = (x) => `<g transform="translate(${x} 0)">${R(0, 560, 1040, 480, 40, '#2f9c8f')}${R(0, 900, 1040, 50, 0, '#fff4dc')}${[40, 290, 540, 790].map((a, i) => R(a, 620, 210, 220, 22, '#ffe9bd') + (i % 2 ? `<path d="M${a + 60} 840 q0 -80 45 -80 t45 80z M${a + 105} 755 m-32 0 a32 32 0 1 0 64 0 a32 32 0 1 0 -64 0" fill="#23786f"/>` : '')).join('')}</g>`;
    return fond('#f7eedb') + carreaux + `<path d="M-100 -100 H1180 V220 Q540 60 -100 220z" fill="#3b2a6e"/>` + R(-100, 940, 1280, 180, 0, '#1c1433') + wagon(20 + tr) + wagon(-1060 + tr) + wagon(1100 + tr)
      + `<g filter="url(#om)">${R(250, 320, 580, 140, 14, '#2743a8')}</g>` + R(264, 334, 552, 112, 8, 'none', 'stroke="#fff" stroke-width="5"') + tx('GÉMEAUX', 540, 416, 80)
      + fondSol('#8a7f98', 1090) + R(-100, 1090, 1280, 26, 0, '#ffd23f') + R(170, 1270, 740, 40, 16, '#ef8f3b') + R(230, 1300, 30, 100, 6, '#4a2b1c') + R(820, 1300, 30, 100, 6, '#4a2b1c')
      + perso(t, { look: 'bavard', x: 380, y: 1400, e: 1.08, assis: 1, exp: 'joie', regard: [1, 0], parle: 1, md: [170, -400 + Math.sin(t * 8) * 26], pd: 1, mg: [-80, -210], tete: 4 }) + perso(t, { look: 'toi', x: 710, y: 1400, e: 1.08, assis: 1, exp: t > m ? 'surpris' : 'joie', regard: [-1, 0], parle: t < m && Math.sin(t * 2) > 0, mg: [-40, -300], pg: -1, md: [70, -210], tete: -4 })
      + etiquette(540, 560, 'DERNIER MÉTRO 00:47', saute((t - m) * 1.7), '#1c1433', '#ffb32e', 52, -2) + coeur(545, 700 + Math.sin(t * 4) * 8, 1.7 * saute((t - T('pour')) * 1.7), '#e8433f') + VIG;
  },
  blagues(t, lt, T) {
    const l = T('là'), d = T("d'accord"), k = doux((t - l) / 1.4), c = CONST['Gémeaux'], q = doux((t - d + .2) / .6);
    const P = ([x, y]) => [540 + (x - 35) * 10, 130 + y * 4.6];
    let s = ''; c.l.forEach(([a, b], i) => { const kk = cl(k * c.l.length - i); if (kk <= 0) return; const [x1, y1] = P(c.e[a]), [x2, y2] = P(c.e[b]); s += `<path d="M${x1} ${y1} L${mix(x1, x2, kk)} ${mix(y1, y2, kk)}" stroke="#ffd98a" stroke-width="6" stroke-linecap="round"/>`; });
    c.e.forEach((e) => { const [x, y] = P(e); s += C(x, y, (24 + e[2] * 9), 'url(#halo)') + C(x, y, 6 + e[2] * 3.4, '#fff4dc'); });
    return fond('url(#nuit)') + etoiles(t, 70, 1200) + `<g opacity="${.25 + .75 * k}">${s}</g>` + immeubles(1330, '#1d1444', '#ffd98a', t, 20) + fondSol('#33215f', 1300) + R(-100, 1290, 1280, 24, 0, '#4b378a')
      + C(540, 1050, 520 * q, 'url(#halo)', 'opacity=".6"')
      + perso(t, { look: 'bavard', x: mix(320, 372, q), y: 1395, e: 1.2, exp: q > .5 ? 'sourire' : 'triste', regard: [q > .5 ? .2 : .1, t > l ? 0 : .7], md: [mix(90, 24, k), mix(-190, -320, k)], pd: 1, tete: q * 3 }) + perso(t, { look: 'reveur', x: mix(760, 708, q), y: 1395, e: 1.2, dec: .4, exp: q > .5 ? 'sourire' : 'triste', regard: [q > .5 ? -.2 : -.1, t > l ? 0 : .7], mg: [mix(-90, -24, k), mix(-190, -320, k)], pg: -1, tete: -q * 3 }) + VIG;
  },
  soiree(t, lt, T) {
    const s = T('avec', 1) - .15, d = T('passes', 1) - .25;
    if (t < s) return fond('#b8a9c9') + C(540, 640, 400, '#cbbfd8') + fondSol('#8d7da3', 1330) + perso(t, { look: 'toi', x: 290, y: 1400, e: 1.2, exp: 'sourire', regard: [.6, 0], md: [90, -290], pd: 1 }) + perso(t, { look: 'fade', x: 800, y: 1400, e: 1.2, exp: 'sourire', regard: [-.6, 0], mg: [-90, -290], pg: -1 }) + verre(445, 1010) + verre(645, 1010)
      + etiquette(540, 420, '1 bonne soirée', saute((t - T('une')) * 1.7), '#fff4dc', '#2a1a40', 74, -2) + VIG;
    const k = doux((t - d) / .3), bal = [1, 2, 3, 4, 5, 6, 7].map(i => C(alea(i) * 1080, 120 + alea(i + 4) * 700, 46, ['#ffd23f', '#ef6a5b', '#7df0d8'][i % 3], `opacity="${.25 + .3 * Math.abs(Math.sin(t * 5 + i))}"`)).join(''), sa = Math.abs(Math.sin(t * 7)) * 46;
    const haut = `<g>${fond('#7a2fa0')}${bal}${C(540, 60, 90, '#dfe6ff')}<path d="M456 40 H624 M452 70 H628 M540 -30 V150 M500 -20 V140 M580 -20 V140" stroke="#9aa6d8" stroke-width="5"/>${fondSol('#4c1b6b', mix(1330, 830, k))}<g transform="translate(0 ${mix(0, -505, k)})">${perso(t, { look: 'toi', x: 340, y: 1395, e: mix(1.2, .93, k), exp: 'joie', mg: [-170, -540 + sa], md: [170, -470 - sa], saut: sa, pg: -1, pd: 1, rot: Math.sin(t * 7) * 4 })}${perso(t, { look: 'bavard', x: 740, y: 1395, e: mix(1.2, .93, k), exp: 'joie', mg: [-170, -470 - sa], md: [170, -560 + sa], saut: 46 - sa, pg: -1, pd: 1, rot: -Math.sin(t * 7) * 4 })}</g></g>`;
    const y0 = mix(2000, 930, k);
    const bas = `<g transform="translate(0 ${y0})"><clipPath id="ba"><rect x="-100" y="0" width="1280" height="1200"/></clipPath><g clip-path="url(#ba)">${fond('url(#nuit)')}${etoiles(t, 60, 600)}${lune(880, 130, 62)}<path d="M90 90 l150 60" stroke="#fff4dc" stroke-width="6" stroke-linecap="round" opacity="${cl(1 - Math.abs((t - d - .45) * 4))}"/>${fondSol('#2a1d5e', 440)}${perso(t, { look: 'toi', x: 400, y: 490, e: .72, exp: 'sourire', regard: [.3, -1], tete: 8, md: [70, -220] })}${perso(t, { look: 'reveur', x: 620, y: 490, e: .72, exp: 'sourire', regard: [0, -1], tete: -6, md: [170, -580], mg: [-90, -220] })}</g>${R(-100, -10, 1280, 20, 0, '#ffd23f')}</g>`;
    return haut + bas + etiquette(210, mix(420, 200, k), 'n°1', saute((t - s - .3) * 1.7), '#ffd23f', '#2a1a40', 72, -5) + etiquette(210, 1040, 'n°2', saute((t - d - .15) * 1.7), '#5f7bf0', '#fff', 72, 4) + VIG;
  },
  fin(t, lt, T) {
    const a = saute((t - T('lequel')) * 1.6), b = saute((t - T('deux')) * 1.6);
    return `<rect x="-100" y="-100" width="640" height="2120" fill="#4159c9"/><rect x="540" y="-100" width="640" height="2120" fill="#f2b430"/>`
      + tx('Gémeaux ?', 540, 300, 138, '#fff4dc', { k: 't', p: 'stroke="#1a1033" stroke-width="22" paint-order="stroke" stroke-linejoin="round"' })
      + perso(t, { look: 'bavard', x: 285, y: 1395, e: 1.2, exp: 'malin', regard: [.8, 0], md: [mix(100, 178, a), mix(-200, -400, a)], mg: [-86, -200], pd: a > .5 ? 1 : -1 }) + perso(t, { look: 'reveur', x: 795, y: 1395, e: 1.2, dec: 2, exp: 'malin', regard: [-.8, 0], mg: [mix(-100, -178, a), mix(-200, -400, a)], md: [86, -200], pg: a > .5 ? -1 : 1 })
      + etiquette(285, 500, 'n°1 le bavard', b, '#fff4dc', '#2a1a40', 52, -4) + etiquette(795, 500, 'n°2 le rêveur', saute((t - T('deux') - .18) * 1.6), '#fff4dc', '#2a1a40', 52, 4) + etiquette(540, 1010, 'Envoie-la à ton Gémeaux', saute((t - T('envoie')) * 1.7), '#e8433f', '#fff', 60, -2) + G(540, 1150, saute((t - T('envoie') - .25) * 1.7), 0, `<g filter="url(#om)">${R(-330, -48, 660, 96, 48, '#ffd23f')}</g>` + tx('Ton aperçu 2027 offert, en bio', 0, 15, 44, '#2a1a40')) + VIG;
  },
  site(t, lt, T) {
    const a = saute((lt - .1) * 1.4), o = saute((t - T('offert')) * 1.6), l = saute((t - T('lien')) * 1.6);
    return fond('url(#nuit)') + etoiles(t, 80, 1500) + C(540, 640, 620, 'url(#halo)', 'opacity=".55"')
      + perso(t, { look: 'bavard', x: 190, y: 1420, e: .98, exp: 'joie', regard: [.6, -.7], md: [130, -560], mg: [-86, -200] }) + perso(t, { look: 'reveur', x: 890, y: 1420, e: .98, dec: 2, exp: 'joie', regard: [-.6, -.7], mg: [-130, -560], md: [86, -200], pg: 1 })
      + G(540, 560, a, Math.sin(t * 1.5) * 1.5, `<g filter="url(#om)">${R(-270, -330, 540, 680, 40, '#fff4dc')}</g>${R(-246, -306, 492, 632, 26, 'none', 'stroke="#d8921a" stroke-width="6"')}` + tx('Ton année', 0, -190, 78, '#2a1a40', { k: 't' }) + tx('2027', 0, -40, 176, '#d8921a', { k: 'i' }) + `<path d="M-200 130 Q-150 40 -100 90 T0 60 T100 100 T200 10" fill="none" stroke="#5f7bf0" stroke-width="12" stroke-linecap="round" stroke-dasharray="620" stroke-dashoffset="${620 * (1 - doux((lt - .4) / 1.3))}"/>` + tx('selon ton signe', 0, 215, 46, '#6b5a78') + tx('et ta date de naissance', 0, 272, 40, '#6b5a78'))
      + G(862, 200, o, 12, `<g filter="url(#om)">${C(0, 0, 118, '#e8433f')}</g>` + tx('Aperçu', 0, -10, 46) + tx('offert', 0, 42, 52)) + G(540, 1010, l, 0, `<g filter="url(#om)">${R(-290, -72, 580, 144, 72, '#ffd23f')}</g>` + tx('ton2027.app', 0, 28, 82, '#2a1a40')) + G(540, 1150, l, 0, tx('Divertissement', 0, 0, 34, '#fff', { p: 'opacity=".7"' })) + VIG;
  },
};
function rayons(t, x, y, c) { let s = ''; for (let i = 0; i < 14; i++) s += `<path d="M0 0 L1700 -110 L1700 110z" fill="${c}" transform="translate(${x} ${y}) rotate(${i * 360 / 14 + t * 7})"/>`; return s; }
function rayonsCourts(x, y, u) { let s = ''; for (let i = 0; i < 9; i++) s += `<path d="M0 ${-120 - u * 500} v-60" stroke="#ffd23f" stroke-width="12" stroke-linecap="round" opacity="${cl(1 - u * 2.6)}" transform="translate(${x} ${y}) rotate(${i * 22.5 - 90})"/>`; return s; }
const assiette = (x, y) => `<ellipse cx="${x}" cy="${y}" rx="86" ry="22" fill="#d9c9b0"/><ellipse cx="${x}" cy="${y - 5}" rx="86" ry="22" fill="#fff"/><ellipse cx="${x}" cy="${y - 12}" rx="44" ry="14" fill="#f2b430"/><circle cx="${x + 12}" cy="${y - 20}" r="9" fill="#e8433f"/>`;
const verre = (x, y) => `<path d="M${x - 36} ${y - 70} h72 l-8 60 q-28 26 -56 0z" fill="#fff" opacity=".85"/><path d="M${x - 32} ${y - 42} h64 l-4 30 q-28 24 -56 0z" fill="#cf4a40"/><path d="M${x} ${y} v44 m-24 0 h48" stroke="#fff" stroke-width="8" stroke-linecap="round"/>`;
// Silhouette de dos qui chuchote, au premier plan.
const commere = (t, x, y, s, d) => `<g transform="translate(${x} ${y + Math.sin(t * 5 + d) * 7}) scale(${s} 1) rotate(${Math.sin(t * 3 + d) * 3})"><path d="M-190 300 V-60 Q-180 -160 -60 -170 H60 Q180 -160 190 -60 V300z" fill="#3a1530"/><circle cx="0" cy="-250" r="112" fill="#3a1530"/><circle cx="40" cy="-352" r="46" fill="#3a1530"/></g>`;
