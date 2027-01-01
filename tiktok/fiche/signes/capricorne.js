// Tout ce qui est propre au Capricorne.
// Petite chèvre à cravate. o : yeux ('ouverts' | 'joie' | 'malin'), regard, pince (patte levée)
function chevre(t, x, y, e, o = {}) {
  const b = Math.sin(t * 3) * 4, l = o.pince || 0, poil = '#cdb08a', clair = '#f1e2c6', corne = '#7a5432';
  const corneD = P('M34 -150 C44 -236 116 -262 158 -222 C116 -224 92 -192 88 -128z', corne) + P('M52 -178 L84 -164 M72 -212 L100 -192 M104 -234 L122 -212', 'none', `stroke="${ENCRE}" stroke-width="6" stroke-linecap="round"`);
  const patte = (px) => R(px - 17, 28, 34, 46, 10, poil) + R(px - 17, 60, 34, 16, 6, ENCRE, '');
  return `<g transform="translate(${x} ${y}) scale(${e})">` + P('M100 0 q46 -10 40 -46 q-34 0 -52 26z', clair) + patte(-62) + patte(62) + P('M-104 20 C-108 -60 108 -60 104 20 C100 66 -100 66 -104 20z', poil) + patte(-24) + `<g transform="rotate(${l * -118} 34 34)">${patte(30)}</g>`
    + `<g transform="translate(0 ${b})">` + corneD + `<g transform="scale(-1 1)">${corneD}</g>` + [1, -1].map(s => `<g transform="scale(${s} 1)">` + P('M76 -100 C120 -128 166 -104 172 -72 C136 -58 100 -62 76 -76z', poil) + P('M98 -90 C122 -102 142 -92 150 -80', 'none', 'stroke="#e79a9a" stroke-width="12" stroke-linecap="round"') + '</g>').join('')
    + P('M-20 0 L20 0 L12 22 L26 74 L0 96 L-26 74 L-12 22z', BORD) + P('M-28 -6 Q0 66 28 -6z', clair)
    + P('M-94 -92 C-94 -174 94 -174 94 -92 C94 -34 60 14 0 14 C-60 14 -94 -34 -94 -92z', poil) + P('M-26 -152 Q-20 -112 0 -128 Q20 -112 26 -152 Q0 -168 -26 -152z', clair, '') + `<ellipse cx="0" cy="-24" rx="54" ry="34" fill="${clair}" ${TR}/>` + C(-15, -36, 6, ENCRE, '') + C(15, -36, 6, ENCRE, '')
    + P(o.yeux === 'joie' ? 'M-24 -20 q24 24 48 0' : o.yeux === 'malin' ? 'M-20 -12 q22 10 36 -8' : 'M-18 -14 H18') + yeux(o, -44, 44, -88) + joues(-72, 72, -56) + '</g></g>';
}
FICHES.Capricorne = {
  accent: '#2f6b4a', mascotte: chevre, taille: .85, secret: 'deux', derniere: 'Ajoute toujours une ligne à sa liste',
  dates: [['DÉCEMBRE', '22'], ['JANVIER', '19']],
  lignes: [['Élément', 'Terre'], ['Planète', 'Saturne'], ['Jour', 'Samedi'], ['Couleurs', 'Noir, marron'], ['Pierre', 'Onyx'], ['Métal', 'Plomb'], ['Chiffre', '8'], ['En amour', 'Des actes, pas de discours'], ['Ça colle', 'Taureau, Vierge, Scorpion, Poissons'], ['Son opposé', 'Cancer'], ['2027', 'Pleine lune le 18 juillet']],
  planetes: ['Saturne'], planeteMot: ['La planète du temps', 'temps'], jour: 'Samedi', couleurs: [['Noir', '#1d1626'], ['Marron', '#7a4a2a']],
  pierre: ["L'onyx", "l'onyx", '#15101f', '#2b2438', 'galet'], chiffre: ['8', 'huit'],
  metal: ['Le plomb', 'plomb', '#59627a', () => P('M-46 -96 C-46 -170 46 -170 46 -96', 'none', `stroke="${ENCRE}" stroke-width="40"`) + P('M-46 -96 C-46 -170 46 -170 46 -96', 'none', 'stroke="#aab1bf" stroke-width="24"') + P('M-96 -96 H96 L160 150 H-160z', '#7d8494') + P('M-70 -66 L-116 110', 'none', 'stroke="#c3c9d4" stroke-width="14" stroke-linecap="round"') + tx('10 kg', 10, 66, 84, '#fff', 't')],
  compat: [['Taureau', '#a8703f'], ['Vierge', '#7d8c3a'], ['Scorpion', '#8e1f3b'], ['Poissons', '#2f9c8f']],
  metiers: ['Architecte', 'Médecin', 'Comptable', "Chef d'entreprise"], tout: ['Tout ce qui se construit', 'construit'],
  icones: () => [P('M-80 70 V-10 L0 -76 L80 -10 V70z', '#f2d7a8') + R(-22, 10, 44, 60, 4, BORD) + P('M-96 4 L0 -78 L96 4'), P('M-60 -70 V-20 C-60 40 40 40 40 -20 V-70 M-10 26 C-10 90 70 90 70 34', 'none', `stroke="${ENCRE}" stroke-width="16" stroke-linecap="round"`) + C(70, 14, 24, '#cfd6e2'), R(-62, -86, 124, 170, 18, '#59627a') + R(-42, -66, 84, 40, 8, '#cfeccf') + [0, 1, 2, 3, 4, 5].map(i => R(-42 + (i % 3) * 32, -6 + (i / 3 | 0) * 38, 22, 24, 6, '#fff', '')).join(''), R(-84, -38, 168, 112, 16, '#8a5a34') + P('M-34 -38 V-68 H34 V-38 M-84 12 H84') + R(-14, 0, 28, 28, 6, OR)],
  ciel: ['JUILLET 2027', '18', 'lune'],
  scenes: {
    terre(t, lt, T) {
      const m = T('montagne'), h = T('finit'), s = T('sommet'), k = ease((t - h) / (s - h + .1)), z = ease((t - m + .2) / .7);
      return titre('Ton élément') + `<clipPath id="ter"><rect x="-404" y="-240" width="808" height="490" rx="24"/></clipPath><g clip-path="url(#ter)"><rect x="-404" y="-240" width="808" height="490" fill="#cfe6f2"/>` + C(-270, -150, 46, '#ffd97a', '') + G(0, (1 - z) * 420 + 45, 1, 0, P('M-430 270 L-190 0 L-60 130 L60 270z', '#8fae8a') + P('M-250 270 L150 -130 L430 200 V270z', '#8a6a4d') + P('M92 -72 L150 -130 L206 -64 L176 -46 L150 -70 L122 -42z', '#fff')) + P('M-430 215 Q-150 185 100 212 T430 205 V270 H-430z', '#5f8a4e') + (t > s ? G(222, -107, saut1(t, s), 0, P('M0 40 V-60') + P('M0 -60 L70 -38 L0 -14z', BORD)) : '') + chevre(t, mix(-250, 140, k), mix(178, -108, k), .42, { yeux: t > s ? 'joie' : 'malin', regard: 1, pince: t > s ? 1 : 0 }) + '</g>' + valeur('La terre', saut1(t, T('terre')), '#6b4a30');
    },
    telephone(t, lt, T) {
      const g = T('gère') - .1, on = t < g, v = on ? Math.sin(t * 40) * 5 * (Math.sin(t * 4) > -.3 ? 1 : 0) : 0, q = ['Maman', 'Ton frère', 'Le boulot'], d = T("quelqu'un") - .1;
      return tel(-200, -40, 330, 560, tx(on ? 'Appel entrant' : 'En ligne', 0, -180, 38, '#a3937a') + C(0, -70, 70, '#d9c6f0') + tx('?!', 0, -46, 74, VIOLET, 't') + C(-68, 140, 44, '#c9403f') + C(68, 140, 44, '#3f9a5c'), v) + q.map((s, i) => bulle(195, -250 + i * 105, s, i % 2 ? '#e6dbc4' : '#fff', ENCRE, saut1(t, d + i * .35), 290, 80)).join('') + chevre(t, 190, 275, .9, { yeux: on ? 'ouverts' : 'malin', regard: -1, pince: on ? 0 : 1 }) + (on ? '' : pastille('Je gère.', -110, 320, saut1(t, g)));
    },
    blague(t, lt, T) {
      const v = T('vrai'), r = T('ratent') - .2, bl = T('blague'), rit = t > bl + .9, L = [[-290, '#f3c9a5', '#5a3a28', 1], [-100, '#c98f66', '#1f1420', 0], [95, '#e8b48c', '#c98a3a', 1], [290, '#8d5b3c', '#2b1a14', 0]];
      return (t < v ? pastille('Zéro humour ?', 0, -290, saut1(t, T('sans')), VIOLET) : bulle(0, -312, '« Je plaisante. »', '#fff', ENCRE, saut1(t, bl), 560, 110, 60)) + L.map(([x, p, c, ok], i) => tete(x, -55 + (rit && ok ? Math.sin(t * 16 + i) * 8 : 0), .95, p, c, rit ? (ok ? 'rire' : 'plat') : 'plat') + (t > r && !ok ? G(x, -172, saut1(t, r), 0, tx('?', 0, 0, 92, BORD, 't')) : '')).join('') + chevre(t, 0, 285, 1.1, { yeux: 'ouverts' });
    },
    sacs(t, lt, T) {
      const c = T('conduis') - .2, k = saut1(t, T('sacs')); if (t < c) {
        const sac = (x, y, col, r) => G(x, y, k, r + Math.sin(t * 5) * 3, P('M-30 -56 C-30 -110 30 -110 30 -56') + P('M-60 -56 H60 L72 70 H-72z', col));
        return pastille('Je t’aime', -170, -290, saut1(t, T('grand')), '#d8cbb0', '#8d7d62', 50) + (t > T('discours') - .2 ? P('M-320 -290 H-20', 'none', `stroke="${BORD}" stroke-width="12" stroke-linecap="round"`) : '') + chevre(t, 0, 200, 1.6, { yeux: 'malin' }) + sac(-240, 180, '#c9502f', -6) + sac(250, 180, VIOLET, 6) + sac(-320, 60, OR, -10) + sac(325, 60, BLEU, 10) + valeur('Je les prends', k, BORD, 345, 70);
      }
      const d = (t * 420) % 200; return nuit('route', P('M-420 220 H420 V400 H-420z', '#3a3550', '') + [0, 1, 2, 3, 4, 5].map(i => R(-420 + i * 200 - d, 296, 110, 14, 7, OR, '')).join('') + G(0, Math.sin(t * 12) * 3, 1, 0, chevre(t, -70, 80, .75, { yeux: 'joie', regard: 1 }) + tete(120, 20, .72, '#f3c9a5', '#5a3a28', 'sourire') + P('M-330 220 V110 Q-330 80 -290 76 L330 76 Q352 80 352 120 V220z', BORD) + P('M-215 80 L-165 -110 H170 L240 80', 'none', `stroke="#8fa0d8" stroke-width="16" stroke-linejoin="round"`) + C(-190, 222, 58, ENCRE) + C(-190, 222, 24, '#cfd6e2') + C(210, 222, 58, ENCRE) + C(210, 222, 24, '#cfd6e2') + R(316, 116, 40, 32, 10, '#ffe9a8')) + tx('Dors, je conduis', 0, -270, 74, '#fff4dc', 't'));
    },
    vacances(t, lt, T) { return titre('Dossier : les vacances') + listeCochee(t, [['Départ', '6 h 12', T("l'heure")], ['Plan B', 'imprimé', T('b')], ['Plan C', 'plastifié', T('c.')]]) + chevre(t, 10, 306, .62, { yeux: 'malin' }); },
    cancer(t, lt, T) {
      const c = T('câlin'), m = T('mail'), q = Math.sin(t * 7) * 8, on = t > c, pince = (s) => `<g transform="scale(${s} 1)">` + P(`M100 20 Q170 10 168 ${-50 - q}`, 'none', `stroke="${ENCRE}" stroke-width="30" stroke-linecap="round"`) + P(`M100 20 Q170 10 168 ${-50 - q}`, 'none', 'stroke="#e2673f" stroke-width="15" stroke-linecap="round"') + `<g transform="translate(168 ${-86 - q})">` + P('M0 40 C-60 10 -50 -60 -14 -66 L-4 -20 L20 -70 C64 -50 60 20 0 40z', '#e2673f') + '</g></g>';
      const crabe = G(-220, 130, .84, 0, [0, 1, 2].map(i => [1, -1].map(s => P(`M${s * (60 + i * 22)} ${50 - i * 12} q${s * 34} 6 ${s * 40} 42`)).join('')).join('') + pince(1) + pince(-1) + P('M-46 -50 V-88 M46 -50 V-88') + `<ellipse cx="0" cy="10" rx="122" ry="78" fill="#e2673f" ${TR}/>` + yeux({ yeux: on ? 'joie' : 'ouverts', regard: 1 }, -46, 46, -96, 28) + P('M-28 16 q28 30 56 0') + joues(-76, 76, 8));
      return titre('Ton opposé : le Cancer') + crabe + chevre(t, 215, 200, .9, { yeux: 'ouverts', regard: -.2 }) + (on ? bulle(-215, -160, 'Un câlin ?', '#fff', ENCRE, saut1(t, c), 300, 90, 48) + G(215, 200, saut1(t, m - .5), 0, R(-120, -20, 240, 130, 14, '#cfd6e2') + tx('« Cordialement »', 0, 56, 28, '#59627a') + R(-150, 104, 300, 24, 12, '#8f97a8')) : coeur(0, -130, saut1(t, T("s'attire")) * .8, BORD)) + (t > m ? pastille("2 minutes, j'arrive", 0, 335, saut1(t, m), BORD, '#fff', 48) : '');
    },
    derniere(t, lt, T) {
      const d = T('dis'), m = T('mais'), a = T('ajoutes'), f = T('ligne', 1); if (t < d) return annonce(t, lt);
      if (t < m) return chevre(t, 0, 150, 1.6, { yeux: 'malin', regard: 1 }) + pastille('Après, je me repose', 0, 310, saut1(t, T('reposeras')), VIOLET);
      const L = [['Répondre aux mails', 1], ['Appeler la banque', 1], ['Faire les courses', 1], ['Me reposer', 0]], n = ['Ranger le garage', 'Refaire le budget', 'Aider Maman'];
      return R(-350, -340, 700, 560, 24, '#fff') + tx('Ma liste', 0, -268, 60, BORD, 't') + [...L.slice(0, 3), ...n.map((s, i) => [s, 0, a + i * .32]).filter(x => t > x[2]), L[3]].map(([s, ok, q], i) => { const y = -200 + i * 62, k = q ? saut1(t, q) : 1, rep = s === 'Me reposer'; return `<g opacity="${cl(k)}">` + R(-310, y - 32, 40, 40, 8, '#efe3c8', '') + (ok ? P(`M-303 ${y - 12} l12 13 l22 -28`, 'none', `stroke="${BORD}" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"`) : '') + tx(s, -245, y + 4, 44, q ? BORD : rep ? VIOLET : '#a3937a', '', 'start') + '</g>'; }).join('') + chevre(t, 235, 305, .85, { yeux: t > f ? 'joie' : 'malin', regard: -1, pince: t > a ? .6 : 0 });
    },
  },
};
