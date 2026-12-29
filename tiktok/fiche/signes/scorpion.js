// Tout ce qui est propre au Scorpion : couleurs, lignes de la fiche, mascotte, scènes.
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
FICHES.Scorpion = {
  accent: '#8e1f3b', mascotte: scorpion, secret: 'faux', derniere: 'Vérifie que tout le monde est rentré',
  dates: [['OCTOBRE', '23'], ['NOVEMBRE', '21']],
  lignes: [['Élément', 'Eau'], ['Planètes', 'Mars et Pluton'], ['Jour', 'Mardi'], ['Couleurs', 'Bordeaux, noir'], ['Pierre', 'Grenat'], ['Métal', 'Fer'], ['Chiffre', '8'], ['En amour', 'Tout ou rien'], ['Ça colle', 'Cancer, Poissons, Vierge, Capricorne'], ['Son opposé', 'Taureau'], ['2027', 'Pleine lune le 20 mai']],
  planetes: ['Mars', 'Pluton'], jour: 'Mardi', couleurs: [['Bordeaux', '#8e1f3b'], ['Noir', '#1d1626']],
  pierre: ['Le grenat', 'grenat', '#a3203f', '#c93a58', 'taille'], chiffre: ['8', 'huit'],
  metal: ['Le fer', 'fer', '#59627a', () => P('M-120 160 L-150 40 C-190 -190 190 -190 150 40 L120 160 L50 150 L70 40 C90 -70 -90 -70 -70 40 L-50 150z', '#8f97a8') + [[-128, 20], [-104, -66], [104, -66], [128, 20], [-100, 106], [100, 106]].map(([x, y]) => C(x, y, 11, ENCRE, '')).join('') + P('M-118 -50 Q-90 -110 -30 -122', 'none', 'stroke="#dfe4ee" stroke-width="12" stroke-linecap="round"')],
  compat: [['Cancer', '#3f7fb8'], ['Poissons', '#2f9c8f'], ['Vierge', '#7d8c3a'], ['Capricorne', '#8a5a34']],
  metiers: ['Psy', 'Enquêteur', 'Chirurgien', 'Journaliste'], tout: ['Tout ce qui creuse', 'creuse'],
  icones: () => [P('M-90 10 h170 q20 0 20 20 v24 h-200z M-90 10 v-50 q0 -20 24 -20 q22 0 22 22 v48', VIOLET), C(-14, -14, 54, '#d6ecff') + P('M26 26 L76 76', 'none', `stroke="${ENCRE}" stroke-width="24" stroke-linecap="round"`), P('M-80 60 L30 -50 Q70 -80 82 -58 Q88 -20 42 -6 L-60 74z', '#cfd6e2') + P('M-80 60 L-20 0 L6 26 L-60 74z', BLEU), R(-34, -84, 68, 110, 34, '#59627a') + P('M-58 -10 q0 60 58 60 t58 -60 M0 50 V84 M-34 84 H34')],
  ciel: ['MAI 2027', '20', 'lune'],
  scenes: {
    eau(t, lt, T) {
      const f = T('profonde'), z = ease((t - f) / 1.1); let v = ''; for (const [y, a, o] of [[-190, 24, 1], [-160, 18, .5]]) { v += `<path d="M-420 ${y - z * 90} `; for (let x = -420; x <= 420; x += 20) v += `L${x} ${y - z * 90 + Math.sin(x / 60 + t * 3 * o) * a} `; v += `V420 H-420z" fill="url(#mer)" opacity="${o}"/>`; }
      return `<clipPath id="eau"><rect x="-404" y="-240" width="808" height="490" rx="24"/></clipPath>` + titre('Ton élément') + `<g clip-path="url(#eau)"><rect x="-404" y="-240" width="808" height="490" fill="#ffe3b0"/>` + v + (t > f ? Array.from({ length: 9 }, (_, i) => `<circle cx="${-340 + alea(i) * 680}" cy="${240 - ((t * 90 + alea(i + 5) * 460) % 420)}" r="${6 + alea(i + 3) * 12}" fill="none" stroke="#cfeaff" stroke-width="5" opacity=".7"/>`).join('') : '') + scorpion(t, 30, mix(-95, 110, z), .72, { yeux: t > f ? 'malin' : 'joie' }) + '</g>' + valeur("L'eau", saute((t - T("l'eau")) * 1.8), BLEU);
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
    memoire(t, lt, T) {
      const l = [['La date', 'mardi 14', T('date')], ["L'heure", '21 h 07', T("l'heure")], ['La tenue', 'pull vert', T('portait') - .35]];
      return titre('Dossier : les mensonges') + R(-330, -240, 660, 400, 22, '#fff') + l.map(([a, b, d], i) => { const k = saute((t - d) * 1.8), y = -140 + i * 118; return R(-290, y - 44, 60, 60, 12, '#efe3c8') + (k > .1 ? P(`M-280 ${y - 14} l18 20 l34 -44`, 'none', `stroke="${BORD}" stroke-width="13" stroke-linecap="round" stroke-linejoin="round"`) : '') + tx(a, -200, y + 6, 50, ENCRE, '', 'start') + G(200, y + 6, k, 0, tx(b, 0, 0, 52, BORD, 'i')); }).join('') + scorpion(t, 10, 312, .62, { yeux: 'malin', regard: -.5 });
    },
    taureau(t, lt, T) {
      const d = T('dispute'), on = t > d, h = on ? Math.sin(t * 22) * 22 : 0;
      const taur = G(215, 110, 1, 0, P('M-130 -130 C-190 -170 -190 -240 -150 -262 C-150 -200 -110 -190 -70 -176 M130 -130 C190 -170 190 -240 150 -262 C150 -200 110 -190 70 -176', '#fff4dc') + P('M-130 -110 C-130 -210 130 -210 130 -110 C130 20 96 110 0 110 C-96 110 -130 20 -130 -110z', '#a8703f') + `<ellipse cx="0" cy="46" rx="80" ry="54" fill="#f0c9a0" ${TR}/>` + C(-28, 44, 10, ENCRE, '') + C(28, 44, 10, ENCRE, '') + C(-54, -70, 24, '#fff') + C(54, -70, 24, '#fff') + C(-62, -66, 12, ENCRE, '') + C(46, -66, 12, ENCRE, '') + (on ? P('M-86 -108 L-28 -92 M86 -108 L28 -92') : ''));
      return titre('Ton opposé : le Taureau') + scorpion(t, -190, 130, .86, { yeux: on ? 'malin' : 'ouverts', regard: 1, pince: on ? .6 : 0 }) + taur + (on ? G(20 + h, 262, 1, 8, R(-120, -38, 240, 76, 28, '#2b2438') + C(-76, 0, 16, BORD, '') + [0, 1, 2, 3].map(i => C(-26 + i * 36, 0, 10, '#fff', '')).join('')) : coeur(10, -150, saute((t - T("s'attire")) * 1.8) * .8, BORD));
    },
    derniere(t, lt, T) {
      const d = T('dis'), m = T('mais'), v = T('vérifies'), r = T('rentrés') + .25;
      if (t < d) return `<g opacity=".15">` + recap(t, 9, '') + '</g>' + G(0, -30, saute(lt * 1.6), 0, R(-380, -90, 760, 180, 30, BORD, '') + tx('Dernière ligne', 0, 26, 88, '#fff', 't'));
      if (t < m) return scorpion(t, 20, 60, 1.5, { yeux: 'malin', regard: 1 }) + pastille('Besoin de personne', 0, 290, saute((t - T('besoin')) * 1.8), VIOLET);
      const b = (x, y, s, c, ct, k, w) => G(x, y, k, 0, R(-w / 2, -46, w, 92, 40, c, '') + tx(s, 0, 15, 42, ct));
      return `<clipPath id="nuitc"><rect x="-404" y="-379" width="808" height="758" rx="30"/></clipPath><g clip-path="url(#nuitc)"><rect x="-404" y="-379" width="808" height="758" fill="#2b1d63"/>` + G(-20, -90, 1, 0, R(-270, -250, 540, 480, 50, '#1c1433') + R(-248, -228, 496, 436, 34, CREME, '') + tx('23 h 48', 0, -168, 40, '#a3937a') + b(50, -80, "Bien rentré·e ?", BORD, '#fff', saute((t - v) * 1.8), 380) + (t > r - .5 ? b(-50, 60, t > r ? 'Oui, bien au lit' : '• • •', '#e6dbc4', ENCRE, saute((t - r + .5) * 1.8), 370) : '')) + scorpion(t, 30, 300, .95, { yeux: t > r ? 'joie' : 'ouverts', regard: -.3 }) + '</g>';
    },
  },
};
