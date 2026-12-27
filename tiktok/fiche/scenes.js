// Fiche du Scorpion : une scène par ligne. T('mot') = instant où ce mot est dit.
const LIGNES = [['Élément', 'Eau', 'eau'], ['Planètes', 'Mars et Pluton', 'planetes'], ['Jour', 'Mardi', 'jour'], ['Couleurs', 'Bordeaux, noir', 'couleurs'], ['Pierre', 'Grenat', 'pierre'], ['Métal', 'Fer', 'metal'], ['Chiffre', '8', 'metal'], ['En amour', 'Tout ou rien', 'coeur'], ['Ça colle', 'Cancer, Poissons, Vierge, Capricorne', 'compat'], ['Son opposé', 'Taureau', 'taureau'], ['2027', 'Pleine lune le 20 mai', 'mai']];
const idx = (id) => M.scenes.findIndex(s => s.id === id);
function entete(t, si) {
  const k = si ? 1 : .94 + .06 * ease(t / .3), p = t / M.duree;
  return `<rect x="0" y="0" width="${1080 * p}" height="12" fill="${OR}"/>` + `<g transform="translate(540 318) scale(${k})">` + tx('SCORPION', 0, 0, 142, '#fff4dc', 't') + tx('la fiche complète', 0, 66, 54, OR, 'i') + '</g>';
}
// Chaque nouvelle carte arrive par-dessous, comme une fiche qu'on tourne.
function carte(si, lt, dedans) {
  const k = si ? saute(lt * 1.9) : 1, y = (1 - k) * 90, r = (1 - k) * (si % 2 ? 5 : -5);
  return `<g transform="translate(540 868)">` + `<rect x="-425" y="-400" width="850" height="800" rx="46" fill="#cbb98f" transform="rotate(${si % 2 ? 2.4 : -2.4})"/>` + `<g transform="translate(0 ${y}) rotate(${r})"><rect x="-430" y="-405" width="860" height="810" rx="46" fill="${CREME}" filter="url(#om)"/><rect x="-404" y="-379" width="808" height="758" rx="30" fill="none" stroke="${OR}" stroke-width="5"/>${dedans}</g></g>`;
}
const titre = (s) => tx(s.toUpperCase(), 0, -296, 46, VIOLET);
const valeur = (s, k, c = BORD, y = 330, t = 104) => G(0, y, k, 0, tx(s, 0, 0, t, c, 't'));
const cal = (x, y, mois, j, k, c = BORD, e = 1) => G(x, y, k * e, 0, R(-140, -150, 280, 300, 26, '#fff') + P('M-140 -76 V-124 Q-140 -150 -114 -150 H114 Q140 -150 140 -124 V-76z', c) + [-70, 70].map(a => R(a - 9, -178, 18, 52, 9, OR)).join('') + tx(mois, 0, -94, 42, '#fff') + tx(j, 0, 92, 150, ENCRE, 't'));
function recap(t, ouvert, secret) {
  let s = ''; LIGNES.forEach(([a, b], i) => { const y = -318 + i * 56, k = typeof ouvert === 'number' ? cl((ouvert - i * .07) / .2) : 1; s += `<g opacity="${k}">` + tx(a, -372, y, 33, VIOLET, '', 'start') + tx(b, 372, y, b.length > 30 ? 30 : 37, ENCRE, '', 'end') + `<path d="M-372 ${y + 16} H372" stroke="${OR}" stroke-width="2.5" opacity=".55"/></g>`; });
  return s + secret;
}
const secretFerme = (t) => `<g transform="scale(${1 + .02 * Math.sin(t * 9)})">` + R(-380, 296, 760, 68, 22, BORD, '') + tx('Dernière ligne : à la fin', 0, 343, 40, '#fff') + '</g>';
const SCENES = {
  dates(t, lt, T) { const a = T('23'), b = T('21'); return scorpion(t, 40, 225, 1.25, { yeux: 'malin', pince: .5 + .5 * Math.sin(t * 6) }) + cal(-190, -130, 'OCTOBRE', '23', 1 + .12 * Math.sin(cl((t - a) / .3) * 3.14), BORD, 1.08) + cal(190, -130, 'NOVEMBRE', '21', 1 + .12 * Math.sin(cl((t - b) / .3) * 3.14), VIOLET, 1.08); },
  promesse(t, lt, T) {
    const m = T('dernière'), f = T('faux'); if (t < m) return recap(t, lt * 1.0, secretFerme(t));
    const z = ease((t - m) / .35); return `<g opacity="${1 - z * .85}">` + recap(t, 9, '') + '</g>' + G(0, mix(330, -40, z), mix(1, 1.05, z), 0, R(-380, -80, 760, 160, 30, BORD, '') + tx('Dernière ligne', 0, -10, 62, '#fff', 't') + tx('? ? ?', 0, 56, 56, OR)) + scorpion(t, 20, 285, .8, { yeux: t > f ? 'joie' : 'malin', regard: Math.sin(t * 4) });
  },
  eau(t, lt, T) {
    const f = T('profonde'), z = ease((t - f) / 1.1); let v = ''; for (const [y, a, o] of [[-190, 24, 1], [-160, 18, .5]]) { v += `<path d="M-420 ${y - z * 90} `; for (let x = -420; x <= 420; x += 20) v += `L${x} ${y - z * 90 + Math.sin(x / 60 + t * 3 * o) * a} `; v += `V420 H-420z" fill="url(#mer)" opacity="${o}"/>`; }
    return `<clipPath id="eau"><rect x="-404" y="-240" width="808" height="490" rx="24"/></clipPath>` + titre('Ton élément') + `<g clip-path="url(#eau)"><rect x="-404" y="-240" width="808" height="490" fill="#ffe3b0"/>` + v + (t > f ? Array.from({ length: 9 }, (_, i) => `<circle cx="${-340 + alea(i) * 680}" cy="${240 - ((t * 90 + alea(i + 5) * 460) % 420)}" r="${6 + alea(i + 3) * 12}" fill="none" stroke="#cfeaff" stroke-width="5" opacity=".7"/>`).join('') : '') + scorpion(t, 30, mix(-95, 110, z), .72, { yeux: t > f ? 'malin' : 'joie' }) + '</g>' + valeur("L'eau", saute((t - T("l'eau")) * 1.8), BLEU);
  },
  planetes(t, lt, T) {
    const a = saute((t - T('mars')) * 1.8), b = saute((t - T('pluton')) * 1.8);
    return titre('Tes planètes') + (a < .5 ? attente(-195, -20, 130, t) : '') + (b < .5 ? attente(205, -20, 110, t) : '') + G(-195, -20, a, 0, C(0, 0, 150, '#c9502f') + P('M-120 -50 Q-20 -10 90 -70 M-140 30 Q0 80 130 20', 'none', `stroke="#96341c" stroke-width="16" stroke-linecap="round"`) + C(40, 60, 24, '#96341c', '') + C(-60, 10, 16, '#96341c', '')) + G(-195, 240, a, 0, tx('Mars', 0, 0, 80, '#c9502f', 't')) + G(205, -20, b, 0, C(0, 0, 118, '#8d7fb8') + P('M-10 80 C-90 20 -50 -40 -8 -20 C30 -50 80 10 -10 80z', '#e8dcff', '') + eclats(138, 10, t, VIOLET)) + G(205, 240, b, 0, tx('Pluton', 0, 0, 80, VIOLET, 't'));
  },
  jour(t, lt, T) {
    const k = saute((t - T('mardi')) * 1.8); return titre('Ton jour de chance') + ['L', 'M', 'M', 'J', 'V', 'S', 'D'].map((l, i) => { const on = i === 1 ? cl(k, 0, 1.3) : 0, x = -330 + i * 110; return R(x - 46, -170, 92, 120, 20, on > .1 ? BORD : '#efe3c8', on > .1 ? TR : '') + tx(l, x, -88, 62, on > .1 ? '#fff' : '#a3937a'); }).join('') + scorpion(t, 10, 165, .78, { yeux: k > .2 ? 'joie' : 'ouverts', pince: k > .2 ? 1 : 0 }) + valeur('Mardi', k);
  },
  couleurs(t, lt, T) {
    const pot = (x, c, k, n) => (k < .5 ? attente(x, 10, 120, t) : '') + G(x, -20, k, 0, R(-130, -120, 260, 270, 24, '#fff') + `<ellipse cx="0" cy="-120" rx="130" ry="36" fill="${c}" ${TR}/>` + P(`M-130 -110 V30 Q-105 70 -80 30 V-10 Q-55 -30 -30 10 V70 Q-5 110 20 70 V0 Q50 -30 75 10 V40 Q105 70 130 20 V-110 Q0 -40 -130 -110z`, c)) + G(x, 270, k, 0, tx(n, 0, 0, 74, c, 't'));
    return titre('Tes couleurs') + pot(-200, BORD, saute((t - T('bordeaux')) * 1.8), 'Bordeaux') + pot(200, '#1d1626', saute((t - T('noir')) * 1.8), 'Noir');
  },
  pierre(t, lt, T) {
    const k = saute((t - T('grenat')) * 1.8); return titre('Ta pierre') + G(0, -20, .55 + .45 * cl(k, 0, 1.2), Math.sin(t * 2) * 4, (k > .1 ? eclats(250, 14, t) : '') + P('M-110 -150 H110 L200 -40 L0 180 L-200 -40z', '#a3203f') + P('M-110 -150 L-70 -40 L0 180 L70 -40 L110 -150z', '#c93a58') + P('M-200 -40 H200 M-70 -40 L0 -150 L70 -40') + P('M-120 -120 L-150 -70', 'none', 'stroke="#ffd0da" stroke-width="12" stroke-linecap="round"')) + valeur('Le grenat', k);
  },
  metal(t, lt, T) {
    const h = T('chiffre') - .15; if (t < h) { const k = saute((t - T('fer')) * 1.8); return titre('Ton métal') + G(0, -20, .6 + .4 * cl(k, 0, 1.2), -14 + Math.sin(t * 2) * 3, P('M-120 160 L-150 40 C-190 -190 190 -190 150 40 L120 160 L50 150 L70 40 C90 -70 -90 -70 -70 40 L-50 150z', '#8f97a8') + [[-128, 20], [-104, -66], [104, -66], [128, 20], [-100, 106], [100, 106]].map(([x, y]) => C(x, y, 11, ENCRE, '')).join('') + P('M-118 -50 Q-90 -110 -30 -122', 'none', 'stroke="#dfe4ee" stroke-width="12" stroke-linecap="round"')) + valeur('Le fer', k, '#59627a'); }
    const k = saute((t - T('huit')) * 1.6); return titre('Ton chiffre') + G(0, 20, 1, 0, eclats(270, 16, t)) + G(0, 150, .5 + .5 * cl(k, 0, 1.25), 0, tx('8', 0, 0, 500, BORD, 't'));
  },
  regard(t, lt, T) {
    const f = T('fait'), z = ease((t - f) / .3), q = (x, m) => { const o = m ? z : 0; return G(x, 60, 1, 0, C(0, 0, 92, m ? '#f3c9a5' : '#d9a57c') + (m ? C(-32, -10, 11, ENCRE, '') + C(32, -10, 11, ENCRE, '') + P('M-34 50 q34 -30 68 0') : C(-32, -10, 11, ENCRE, '') + C(32, -10, 11, ENCRE, '') + P('M-34 34 q34 30 68 0')) + (m ? G(o * 90, -o * 110, 1, o * 38, C(0, 0, 96, '#fff') + P('M-52 -14 q18 -26 36 0 M16 -14 q18 -26 36 0 M-46 24 q46 60 92 0z', '#ffd9d9')) : '')); };
    return q(-260, 0) + q(0, 1) + q(260, 0) + scorpion(t, 40, 290, .8, { yeux: 'malin', regard: t > f ? 0 : Math.sin(t * 5) }) + G(0, -225, 1, 0, P('M-190 0 Q0 -140 190 0 Q0 140 -190 0z', '#fff') + C(Math.sin(t * 3) * (1 - z) * 70, 0, 58, BORD) + C(Math.sin(t * 3) * (1 - z) * 70, 0, 24, ENCRE, '')) + (z > 0 ? `<circle cx="20" cy="30" r="${170 * z}" fill="none" stroke="${OR}" stroke-width="14"/>` : '');
  },
  mur(t, lt, T) {
    const v = T('vrai'), z = ease((t - v) / .5); let s = ''; for (let l = 0; l < 7; l++) for (let c = 0; c < 6; c++) { const x = -390 + c * 160 - (l % 2) * 70, y = -300 + l * 78, tr = x > -190 && x < 110 && l > 1; if (tr && z > 0) { if (z < 1) s += G(x + 75, y + 35 + z * 400, 1 - z * .6, z * 90 * (c % 2 ? 1 : -1), R(-75, -35, 150, 70, 8, '#d98a6a')); } else s += R(x, y, 150, 70, 8, (l + c) % 3 ? '#d98a6a' : '#e8a98d'); }
    return `<clipPath id="mur"><rect x="-404" y="-379" width="808" height="650" rx="30"/></clipPath><g clip-path="url(#mur)">` + (z > 0 ? R(-150, -144, 400, 392, 0, '#3a2470', '') : '') + s + (z > 0 ? scorpion(t, -10, mix(420, 205, z), .85, { yeux: 'malin', regard: Math.sin(t * 3.5) }) : '') + '</g>' + (z < .1 ? pastille('Froid ?', 0, 325, saute((t - T('froid')) * 1.8), BLEU) : pastille("Mérite d'entrer ?", 0, 325, saute((t - T('mérite')) * 1.8)));
  },
  coeur(t, lt, T) { const k = T('tout'), z = saute((t - k) * 1.7), b = 1 + .06 * Math.sin(t * 9); return [0, 1, 2, 3, 4, 5, 6].map(i => coeur(-330 + i * 110, 300 - ((t * 190 + alea(i) * 640) % 640), .35, '#f08aa0', Math.sin(t * 3 + i) * 14)).join('') + coeur(0, -60, (t < k ? 1.1 : 1.1 + 1.6 * z) * b, BORD) + (t < k ? '' : G(0, -40, z, 0, tx('Tout', 0, -20, 92, '#fff', 't') + tx('ou rien', 0, 62, 70, OR, 'i'))) + scorpion(t, 20, 285, .75, { yeux: 'joie', pince: 1 }); },
  commentaire(t, lt, T) { const a = T('scorpion'), n = 'Scorpion'.slice(0, Math.max(0, Math.floor((t - a) / .07))), e = t > a + .75; return G(0, -120, 1, 0, R(-370, -85, 740, 170, 85, '#fff') + C(-290, 0, 48, '#d9c6f0') + glyphe('Scorpion', -290, 0, 1, VIOLET) + tx(n || 'Ajouter un commentaire…', -220, 20, n ? 62 : 40, n ? ENCRE : '#a3937a', '', 'start') + G(292, 0, e ? 1 + .15 * Math.sin(cl((t - a - .75) / .3) * 3.14) : .9, 0, C(0, 0, 50, e ? BORD : '#d8cbb0') + P('M-16 -22 L26 0 L-16 22z', '#fff', ''))) + scorpion(t, 30, 250, 1.3, { yeux: 'joie', pince: .5 + .5 * Math.sin(t * 9) }); },
  memoire(t, lt, T) {
    const l = [['La date', 'mardi 14', T('date')], ["L'heure", '21 h 07', T("l'heure")], ['La tenue', 'pull vert', T('portait') - .35]];
    return titre('Dossier : les mensonges') + R(-330, -240, 660, 400, 22, '#fff') + l.map(([a, b, d], i) => { const k = saute((t - d) * 1.8), y = -140 + i * 118; return R(-290, y - 44, 60, 60, 12, '#efe3c8') + (k > .1 ? P(`M-280 ${y - 14} l18 20 l34 -44`, 'none', `stroke="${BORD}" stroke-width="13" stroke-linecap="round" stroke-linejoin="round"`) : '') + tx(a, -200, y + 6, 50, ENCRE, '', 'start') + G(200, y + 6, k, 0, tx(b, 0, 0, 52, BORD, 'i')); }).join('') + scorpion(t, 10, 312, .62, { yeux: 'malin', regard: -.5 });
  },
  compat(t, lt, T) { const L = [['Cancer', 'cancer', -200, -130, BLEU], ['Poissons', 'poissons', 200, -130, '#2f9c8f'], ['Vierge', 'vierge', -200, 185, '#7d8c3a'], ['Capricorne', 'capricorne', 200, 185, '#8a5a34']]; return titre('En amour, ça colle') + L.map(([n, m, x, y, c]) => { const k = saute((t - T(m)) * 1.8); return (k < .5 ? attente(x, y - 20, 88, t) : '') + G(x, y - 20, k, 0, C(0, 0, 94, c) + glyphe(n, 0, 0, 2.1, '#fff')) + G(x, y + 132, k, 0, tx(n, 0, 0, 54, c, 't')); }).join('') + coeur(0, 20, .75 + .06 * Math.sin(t * 9), BORD); },
  taureau(t, lt, T) {
    const d = T('dispute'), on = t > d, h = on ? Math.sin(t * 22) * 22 : 0;
    const taur = G(215, 110, 1, 0, P('M-130 -130 C-190 -170 -190 -240 -150 -262 C-150 -200 -110 -190 -70 -176 M130 -130 C190 -170 190 -240 150 -262 C150 -200 110 -190 70 -176', '#fff4dc') + P('M-130 -110 C-130 -210 130 -210 130 -110 C130 20 96 110 0 110 C-96 110 -130 20 -130 -110z', '#a8703f') + `<ellipse cx="0" cy="46" rx="80" ry="54" fill="#f0c9a0" ${TR}/>` + C(-28, 44, 10, ENCRE, '') + C(28, 44, 10, ENCRE, '') + C(-54, -70, 24, '#fff') + C(54, -70, 24, '#fff') + C(-62, -66, 12, ENCRE, '') + C(46, -66, 12, ENCRE, '') + (on ? P('M-86 -108 L-28 -92 M86 -108 L28 -92') : ''));
    return titre('Ton opposé : le Taureau') + scorpion(t, -190, 130, .86, { yeux: on ? 'malin' : 'ouverts', regard: 1, pince: on ? .6 : 0 }) + taur + (on ? G(20 + h, 262, 1, 8, R(-120, -38, 240, 76, 28, '#2b2438') + C(-76, 0, 16, BORD, '') + [0, 1, 2, 3].map(i => C(-26 + i * 36, 0, 10, '#fff', '')).join('')) : coeur(10, -150, saute((t - T("s'attire")) * 1.8) * .8, BORD));
  },
  metiers(t, lt, T) {
    const c = T('creuse') - .25, L = [['Psy', 'psy', -200, -150], ['Enquêteur', 'enquêteur', 200, -150], ['Chirurgien', 'chirurgien', -200, 130], ['Journaliste', 'journaliste', 200, 130]];
    const ic = [P('M-90 10 h170 q20 0 20 20 v24 h-200z M-90 10 v-50 q0 -20 24 -20 q22 0 22 22 v48', VIOLET), C(-14, -14, 54, '#d6ecff') + P('M26 26 L76 76', 'none', `stroke="${ENCRE}" stroke-width="24" stroke-linecap="round"`), P('M-80 60 L30 -50 Q70 -80 82 -58 Q88 -20 42 -6 L-60 74z', '#cfd6e2') + P('M-80 60 L-20 0 L6 26 L-60 74z', BLEU), R(-34, -84, 68, 110, 34, '#59627a') + P('M-58 -10 q0 60 58 60 t58 -60 M0 50 V84 M-34 84 H34')];
    return titre('Tes métiers') + L.map(([n, m, x, y], i) => { const k = saute((t - T(m)) * 1.8); return (k < .5 ? attente(x, y - 40, 84, t) : '') + G(x, y - 40, k, 0, ic[i]) + G(x, y + 102, k, 0, tx(n, 0, 0, 54, ENCRE, 't')); }).join('') + (t > c ? pastille('Tout ce qui creuse', 0, 325, saute((t - c) * 1.8)) : '');
  },
  mai(t, lt, T) { const k = saute((t - T('20')) * 1.7), l = saute((t - T('20')) * 1.2); return `<clipPath id="ciel"><rect x="-404" y="-379" width="808" height="758" rx="30"/></clipPath><g clip-path="url(#ciel)"><rect x="-404" y="-379" width="808" height="758" fill="#231854"/>` + Array.from({ length: 40 }, (_, i) => `<circle cx="${-400 + alea(i) * 800}" cy="${-370 + alea(i + 30) * 740}" r="${2 + alea(i + 9) * 3}" fill="#ffe9bd" opacity="${.4 + .5 * Math.abs(Math.sin(t * 2 + i))}"/>`).join('') + G(190, mix(300, -150, cl(l, 0, 1.1)), 1, 0, `<circle r="215" fill="#ffe3a0" opacity=".18"/><circle r="165" fill="#ffe3a0"/>` + [[-50, -40, 30], [50, 30, 40], [-30, 70, 20], [60, -70, 18]].map(([x, y, r]) => `<circle cx="${x}" cy="${y}" r="${r}" fill="#eac878"/>`).join('')) + cal(-200, -90, 'MAI 2027', '20', k, BORD, 1.1) + scorpion(t, 40, 285, .95, { yeux: 'joie', pince: l > .3 ? 1 : 0 }) + '</g>'; },
  derniere(t, lt, T) {
    const d = T('dis'), m = T('mais'), v = T('vérifies'), r = T('rentrés') + .25;
    if (t < d) return `<g opacity=".15">` + recap(t, 9, '') + '</g>' + G(0, -30, saute(lt * 1.6), 0, R(-380, -90, 760, 180, 30, BORD, '') + tx('Dernière ligne', 0, 26, 88, '#fff', 't'));
    if (t < m) return scorpion(t, 20, 60, 1.5, { yeux: 'malin', regard: 1 }) + pastille('Besoin de personne', 0, 290, saute((t - T('besoin')) * 1.8), VIOLET);
    const b = (x, y, s, c, ct, k, w) => G(x, y, k, 0, R(-w / 2, -46, w, 92, 40, c, '') + tx(s, 0, 15, 42, ct));
    return `<clipPath id="nuitc"><rect x="-404" y="-379" width="808" height="758" rx="30"/></clipPath><g clip-path="url(#nuitc)"><rect x="-404" y="-379" width="808" height="758" fill="#2b1d63"/>` + G(-20, -90, 1, 0, R(-270, -250, 540, 480, 50, '#1c1433') + R(-248, -228, 496, 436, 34, CREME, '') + tx('23 h 48', 0, -168, 40, '#a3937a') + b(50, -80, "Bien rentré·e ?", BORD, '#fff', saute((t - v) * 1.8), 380) + (t > r - .5 ? b(-50, 60, t > r ? 'Oui, bien au lit' : '• • •', '#e6dbc4', ENCRE, saute((t - r + .5) * 1.8), 370) : '')) + scorpion(t, 30, 300, .95, { yeux: t > r ? 'joie' : 'ouverts', regard: -.3 }) + '</g>';
  },
  fin(t, lt, T) {
    const f = T('ton', 1); if (t < f) return recap(t, 9, R(-380, 296, 760, 68, 22, BORD, '') + tx('Vérifie que tout le monde est rentré', 0, 342, 38, '#fff'));
    const z = ease((t - f) / .3); return scorpion(t, 30, 270, 1.15, { yeux: 'joie', pince: 1 }) + G(0, -190, .7 + .3 * z, 0, tx('Ton 2027', 0, -40, 130, BORD, 't') + tx('en détail', 0, 40, 84, VIOLET, 'i')) + pastille('Aperçu offert', 0, -60, saute((t - T('offert')) * 1.8), OR, ENCRE, 56) + pastille('ton2027.app', 0, 40, saute((t - T('lien')) * 1.8), BORD, '#fff', 60);
  },
};
