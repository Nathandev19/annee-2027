// Un seul signe raconté en scènes : lui, toi, un lieu et une action par phrase. T(mot) = instant où ce mot est dit.
// Repères : points de suite y 215, titre y 350 à 470, sol y 1395, sous-titres à partir de y 1425.
LOOKS.lui = { peau: 'mat', cheveux: '#241a22', haut: '#23705f', haut2: '#17544a', bas: '#26263f', chaussure: '#e9d9b6', motif: '', coupe: 'plat', sens: 1 };
LOOKS.toi = { ...LOOKS.toi, bas: '#3a2a5c' };
LOOKS.ami = { ...LOOKS.fade, haut: '#8b93c9', haut2: '#6f77b0', motif: 'rayures' };
function preparer() {}
const OMB = 'stroke="#1a1033" stroke-width="20" paint-order="stroke" stroke-linejoin="round"';
const SOL = 1395, OR = '#ffd23f', CREME = '#fff4dc', ENCRE = '#2a1a40';
// Écharpe moutarde avec le symbole du signe : on le reconnaît dans toutes les scènes.
const ECHARPE = `<path d="M-70 -428 Q0 -384 70 -428 L76 -392 Q0 -344 -76 -392z" fill="#f2b430"/><path d="M26 -386 L70 -396 L80 -262 L38 -256z" fill="#f2b430"/><path d="M36 -284 l42 -6 M34 -304 l42 -6" stroke="#fff4dc" stroke-width="7"/>`;
const lui = (t, o) => perso(t, { look: 'lui', ...o, devant: ECHARPE + (o.devant || '') });
const toi = (t, o) => perso(t, { look: 'toi', dec: 2, ...o });
const titre = (s, y = 410, c = '#fff', k = 1, max = 100) => G(540, y, k, 0, tx(s, 0, 0, Math.min(max, 1660 / s.length), c, { k: 't', p: OMB }));
const ap = (t, a, v = 1.7) => saute((t - a) * v);
const bord = (s) => `<g filter="url(#om)">${s}</g>`;
const ombreSol = (y = SOL + 5) => `<ellipse cx="540" cy="${y}" rx="620" ry="60" fill="#120a26" opacity=".22"/>`;
// Une lampe dont la lumière suit k (0 éteinte, 1 allumée).
function lampe(x, y, k) {
  return `<path d="M${x - 150} ${y - 560} L${x - 470} ${y + 10} H${x + 470} L${x + 150} ${y - 560}z" fill="#ffe3a0" opacity="${.2 * k}"/>` + C(x, y - 620, 330, 'url(#halo)', `opacity="${.95 * k}"`) + R(x - 9, y - 540, 18, 530, 6, '#8a5a34') + `<ellipse cx="${x}" cy="${y - 6}" rx="88" ry="18" fill="#8a5a34"/><path d="M${x - 78} ${y - 710} h156 l52 172 h-260z" fill="${k > .5 ? '#ffe9a8' : '#6d6190'}"/>`;
}
const clignote = (t) => Math.sin(t * 23) + Math.sin(t * 9.7) + Math.sin(t * 41) > .2 ? 1 : .08;
// Le salon : la même pièce revient trois fois (elle clignote, il répare, il n'est plus là).
function piece(t, k, sombre = 0) {
  return fond(sombre ? '#1a1440' : '#4a3580') + `<g opacity=".22">${[0, 1, 2, 3, 4, 5, 6, 7].map(i => R(i * 160 - 60, -100, 80, 1400, 0, sombre ? '#241b52' : '#5e469b')).join('')}</g>`
    + R(90, 590, 300, 360, 18, CREME) + R(108, 608, 264, 324, 10, '#171040') + `<svg x="108" y="608" width="264" height="324" viewBox="0 0 1080 1326">${etoiles(t, 26, 1300)}${lune(660, 460, 150)}</svg>` + R(234, 608, 12, 324, 0, CREME) + R(108, 764, 264, 12, 0, CREME)
    + R(470, 640, 190, 150, 10, '#f2b430') + R(484, 654, 162, 122, 6, '#2f9c8f') + coeur(565, 722, .9, CREME)
    + R(-100, 1290, 1280, 900, 0, sombre ? '#120d30' : '#2c1f5c') + `<ellipse cx="520" cy="1400" rx="520" ry="58" fill="${sombre ? '#3a2350' : '#c9584f'}" opacity=".6"/>` + lampe(900, 1372, k);
}
const flocons = (t, n, v = 1) => Array.from({ length: n }, (_, i) => { const y = ((alea(i) * 2000 + t * (150 + alea(i + 30) * 130) * v) % 2000) - 40; return C(alea(i + 9) * 1140 - 30 + Math.sin(t * 1.2 + i) * 26, y, 4 + alea(i + 3) * 7, '#fff', `opacity="${.55 + alea(i + 5) * .4}"`); }).join('');
const reverbere = (x, y) => C(x, y - 760, 250, 'url(#halo)') + R(x - 10, y - 740, 20, 740, 6, '#15102f') + `<path d="M${x - 44} ${y - 740} h88 l-16 -96 h-56z" fill="#ffe9a8"/><path d="M${x - 56} ${y - 836} h112 l-34 -40 h-44z" fill="#15102f"/>`;
function rue(t, px = 0) {
  return fond('url(#nuit)') + etoiles(t, 40, 700) + lune(880, 560, 62) + `<g transform="translate(${px * .5} 0)">${immeubles(1230, '#2a1f5e', '#ffd98a', t, 3)}</g><g transform="translate(${px} 0)">${reverbere(70, 1300)}${reverbere(1010, 1300)}</g>` + R(-100, 1225, 1280, 800, 0, '#d9def5') + R(-100, 1225, 1280, 26, 0, '#f4f6ff') + `<ellipse cx="540" cy="1420" rx="700" ry="90" fill="#eef1ff"/>`;
}
function parapluie(x, y, rot) {
  return G(x, y, .92, rot, R(-7, -40, 14, 250, 6, '#3a2a5c') + `<path d="M-330 0 C-320 -210 -130 -270 0 -270 C130 -270 320 -210 330 0 Q275 -48 220 0 Q165 -48 110 0 Q55 -48 0 0 Q-55 -48 -110 0 Q-165 -48 -220 0 Q-275 -48 -330 0z" fill="#ef6a5b"/><path d="M0 -270 C-90 -200 -110 -90 -110 0 Q-55 -48 0 0z M0 -270 C160 -220 220 -110 220 0 Q165 -48 110 0 C110 -90 90 -200 0 -270z" fill="#cf4a40" opacity=".55"/><path d="M-230 -182 Q0 -330 230 -182 Q0 -262 -230 -182z" fill="#fff"/>` + R(-6, -300, 12, 36, 6, '#3a2a5c'));
}
const carton = (x, y, l, h, s = '') => R(x, y - h, l, h, 8, '#c98f57') + R(x, y - h, l, 26, 6, '#b27a45') + R(x + l / 2 - 20, y - h, 40, h * .55, 0, '#e4bd85') + (s ? tx(s, x + l / 2, y - 26, 36, '#6b4322') : '');
const banc = (x, y, L) => R(x - L / 2, y - 210, L, 34, 12, '#a8683a') + R(x - L / 2, y - 330, L, 34, 12, '#a8683a') + R(x - L / 2 + 40, y - 330, 26, 330, 6, '#4a2b1c') + R(x + L / 2 - 66, y - 330, 26, 330, 6, '#4a2b1c');
const gateau = (x, y, k, t) => G(x, y, k, 0, `<ellipse cx="0" cy="6" rx="170" ry="26" fill="#fff"/>` + R(-130, -120, 260, 122, 20, '#7a4526') + `<path d="M-130 -96 q0 -40 30 -40 h200 q30 0 30 40 v16 q-22 34 -44 4 q-22 34 -44 2 q-22 36 -42 0 q-22 32 -44 0 q-22 32 -44 -2 q-20 30 -42 -6z" fill="#ffb3c0"/>` + [0, 1, 2, 3, 4, 5, 6, 7].map(i => R(-112 + i * 30, -186, 12, 52, 4, i % 2 ? OR : '#5f7bf0') + `<path d="M${-106 + i * 30} ${-226 + Math.sin(t * 15 + i) * 3} q14 22 0 36 q-14 -14 0 -36z" fill="#ffcf5c"/>`).join(''));
const fiche = (x, y, k, rot, a, b, c) => G(x, y, k, rot, bord(R(-220, -84, 440, 168, 20, CREME)) + R(-220, -84, 20, 168, 8, c) + tx(a, 8, -14, 42, '#8a6a9c') + tx(b, 8, 48, Math.min(56, 780 / b.length), ENCRE));
const coche = (x, y, k) => G(x, y, k, 0, '<path d="M-22 0 L-6 18 L26 -22" fill="none" stroke="#1f8f6a" stroke-width="15" stroke-linecap="round" stroke-linejoin="round"/>');
// Les cinq points : le spectateur voit ce qu'il reste à entendre.
function points(t, n, act) {
  let s = R(210, 158, 660, 112, 56, '#1a1033', 'opacity=".82"');
  for (let i = 0; i < 5; i++) { const on = t >= n[i], x = 290 + i * 125; s += G(x, 214, on ? .8 + .2 * ap(t, n[i]) : 1, 0, C(0, 0, 42, on ? OR : '#3b2d6b') + tx(i === 4 && !on ? '?' : i + 1, 0, 19, 54, on ? ENCRE : '#a99bd6')); }
  return s;
}
const RENDUS = {
  // Première image déjà complète : lui sous la neige, toi à l'abri, et la phrase écrite.
  parapluie(t, lt, T) {
    const j = T('jamais') - .1, c = T('Capricorne') - .15, m = Math.min(1, .25 + lt / 3.4), z = 1.16 - .12 * doux(lt / 4);
    return `<g transform="translate(540 1100) scale(${z}) translate(-540 -1100)">` + rue(t, -lt * 14) + flocons(t, 45)
      + toi(t, { x: 765, y: SOL, e: 1.1, exp: t > j ? 'surpris' : 'joie', regard: [t > j ? -1 : 0, 0], mg: [-40, -300], md: [40, -300], pg: -1, pd: 1 })
      + lui(t, { x: 290, y: SOL, e: 1.2, exp: t > j ? 'malin' : 'sourire', regard: [t > j ? -.9 : .9, 0], md: [258, -520], pd: 1, devant: `<path d="M-100 -404 q34 -${26 * m} 66 -10 q-10 20 -62 22z M44 -416 q34 -${24 * m} 62 18 l-10 10 q-30 -12 -52 -8z" fill="#fff"/>` })
      // La neige s'empile sur sa tête pendant qu'il te tient le parapluie.
      + G(290, SOL - 640 * 1.2 + 20, 1, -2, `<path d="M-${110} 34 Q-${104} ${-58 * m} 0 ${-88 * m} Q104 ${-58 * m} 112 34 Q56 6 0 14 Q-56 6 -110 34z" fill="#fff"/>`)
      + parapluie(646, 632, 18 + Math.sin(t * 1.6)) + flocons(t + 7, 20, 1.4) + '</g>'
      + tx('Le signe qui t’aime', 540, 235, 94, '#fff', { k: 't', p: OMB }) + tx('sans te le dire', 540, 352, 118, OR, { k: 'i', p: OMB })
      + G(540, 1290, ap(t, c), -3, bord(R(-330, -74, 660, 148, 40, CREME)) + tx('CAPRICORNE', 0, 32, 92, ENCRE)) + VIG;
  },
  cinq(t, lt, T) {
    const a = T('ou') - .15, q = T('Quand') - .2, c = T('cinquième') - .25;
    if (t < a) return fond('#17544a') + rayons(t * 2, 540, 1000, '#1f6b5d') + lui(t, { x: 540, y: 1800, e: mix(1.6, 1.95, ease(lt / .5)), exp: 'surpris', mg: [-60, -330], pg: -1 }) + etiquette(540, 400, 'Tu es Capricorne ?', .85 + .15 * ap(lt, 0), OR, ENCRE, 84, -2) + VIG;
    if (t < q) return fond('#b8453c') + rayons(t * 2, 540, 1000, '#cc544a') + toi(t, { x: 540, y: 1800, e: mix(1.6, 1.95, ease((t - a) / .5)), exp: 'joie', mg: [-50, -330], md: [50, -330], pg: -1, pd: 1 }) + etiquette(540, 400, 'Tu en as un ?', .85 + .15 * ap(t, a), OR, ENCRE, 92, 2) + VIG;
    const L = ['', '', '', '', ''];
    return fond('#2b1d63') + rayons(t * 2, 540, 950, '#36267a') + titre("Quand il aime", 330, '#fff', 1, 118) + G(540, 850, 1, -2, bord(R(-330, -400, 660, 830, 44, CREME)) + [0, 1, 2, 3, 4].map(i => { const k = ap(t, q + .25 + i * .22), s = i === 4 && t > c; return G(0, -310 + i * 155, k * (s ? 1.06 + .03 * Math.sin(t * 9) : 1), 0, R(-280, -58, 560, 116, 26, s ? '#d6374f' : '#efe2c2') + C(-215, 0, 42, s ? OR : '#2b1d63') + tx(i + 1, -215, 20, 56, s ? ENCRE : '#fff') + (i === 4 ? tx(s ? 'à la fin' : '? ? ?', 40, 22, 62, s ? '#fff' : '#8a6a9c') : R(-140, -16, [330, 270, 360, 300][i], 32, 16, '#d3c296'))); }).join('')) + VIG;
  },
  porte(t, lt, T) {
    const a = T("t'aime") - .3, b = T('fais') - .15, s = T('Sauf') - .15, e = T('même') - .2;
    if (t < s) return fond('url(#nuit)') + etoiles(t, 30, 800) + R(-60, 470, 640, 800, 0, '#5a3f9c') + `<path d="M-120 480 L260 250 L640 480z" fill="#3a2670"/>` + C(330, 880, 330, 'url(#halo)') + R(200, 720, 270, 550, 14, '#ffe9a8') + R(-60, 800, 150, 170, 12, '#ffe9a8') + R(-100, 1262, 1280, 800, 0, '#33265f') + R(-100, 1262, 620, 30, 0, '#8a78c9')
      // La voiture attend, moteur allumé.
      + G(880, 1368, 1, Math.sin(t * 40) * .25, `<path d="M-230 -60 Q-226 -160 -130 -170 L-70 -270 Q-60 -288 -30 -288 H130 Q160 -288 176 -262 L230 -160 V-50 H-230z" fill="#ef6a5b"/><path d="M-50 -176 L-8 -252 H52 V-176z M76 -176 V-252 H130 L172 -176z" fill="#bfe3f2"/>` + C(-130, -48, 58, '#1a1033') + C(-130, -48, 26, '#cfd3e6') + C(140, -48, 58, '#1a1033') + C(140, -48, 26, '#cfd3e6') + C(-216, -116, 18, '#ffe9a8'))
      + lui(t, { x: 325, y: SOL - 30, e: 1.1, exp: t > b ? 'blase' : t > a ? 'surpris' : 'sourire', regard: [.9, 0], parle: t > b && t < T('route') + .4, md: t > b ? [150, -400] : [104, -190], pd: 1 })
      + toi(t, { x: 655, y: SOL + 20, e: 1.14, exp: t > b + .6 ? 'blase' : 'joie', regard: [-1, 0], parle: t > a && t < b - .3, mg: [-90, -330] })
      + bulle(730, 560, 420, 150, ["Je t'aime"], ap(t, a), -40, 170, '#fff', '#d6374f', 76, 2) + bulle(370, 400, 620, 200, ['Fais attention', 'sur la route.'], ap(t, b), -40, 220, CREME, ENCRE, 72, -2) + VIG;
    const k = ap(t, e);
    return fond('#2b1d63') + rayons(t * 2, 540, 900, '#36267a') + titre('Traduction', 350, OR, 1, 120)
      + G(540, 610, .85 + .15 * ap(t, s), -1, bord(R(-400, -105, 800, 210, 44, CREME)) + tx('« Fais attention sur la route »', 0, 18, 49, ENCRE)) + G(540, 800, .8 + .2 * k, 0, tx('=', 0, 40, 170, OR, { k: 't' }))
      + G(540, 1000, k, 1, bord(R(-400, -120, 800, 240, 44, '#d6374f')) + tx("« Je t'aime »", 0, 34, 104, '#fff')) + [0, 1, 2, 3].map(i => coeur(190 + i * 235, 1230 + Math.sin(t * 4 + i * 2) * 24, k * (1 + i % 2 * .5), i % 2 ? '#ffb3c0' : '#ff5f78', Math.sin(t * 3 + i) * 12)).join('') + VIG;
  },
  lampe(t, lt, T) {
    const r = T('dit') - .2, c = T('clignotait') - .5;
    return piece(t, clignote(t)) + canape(480, 1330, '#2f9c8f', '#23786f', 760) + lui(t, { x: 300, y: 1404, e: .98, assis: 1, ombre: 0, exp: t > c ? 'malin' : 'blase', regard: [t > c ? 1 : 0, t > c ? -.5 : .9], mg: [-40, -290], md: [40, -290], pg: 1, devant: '' }) + G(300, 1100, 1, 0, `<path d="M-120 -80 L0 -60 L120 -80 V80 L0 100 L-120 80z" fill="#e7e3f2"/><path d="M0 -60 V100 M-100 -46 l80 14 M-100 -14 l80 14 M-100 18 l80 14 M20 -32 l80 -14 M20 0 l80 -14 M20 32 l80 -14" stroke="#a9a4c4" stroke-width="7"/>`)
      + toi(t, { x: 610, y: 1404, e: .98, assis: 1, ombre: 0, exp: 'blase', regard: [1, -.3], parle: t > r, md: [150, -420], pd: 1 }) + bulle(600, 620, 560, 150, ['Elle clignote…'], ap(t, r), 10, 150, '#fff', ENCRE, 66, -2) + titre('Il répare', 410, OR, .85 + .15 * ap(t, T('répare')), 130) + VIG;
  },
  lampe2(t, lt, T) {
    const m = T('marche') - .15, p = T('parle') - .3;
    return piece(t, t > m - .5 ? 1 : .05) + canape(330, 1330, '#2f9c8f', '#23786f', 640) + lui(t, { x: 300, y: 1404, e: .98, assis: 1, ombre: 0, exp: t > p ? 'malin' : 'blase', regard: [t > p ? -1 : 0, t > p ? -.6 : .5], mg: [-60, -210], md: t > p ? [130, -250] : [60, -210] })
      // Le tournevis dépasse encore de sa main.
      + (t > p - .8 ? G(300 + 127, 1404 - 245, 1, 30, R(-12, -60, 24, 74, 8, '#ef6a5b') + R(-5, -128, 10, 70, 2, '#dfe3ef')) : '')
      + toi(t, { x: mix(1250, 690, ease(lt / .8)), y: SOL + 12, e: 1.14, exp: t > m ? 'joie' : 'sourire', regard: [t > p ? -1 : .9, t > p ? 0 : -.4], md: t > m ? [120, -470] : [104, -190], pd: 1, saut: t > m ? 30 * Math.abs(Math.sin(cl((t - m) / .4) * Math.PI)) : 0 })
      + titre(t > p ? 'Et il ne dit rien' : 'Elle marche.', 410, '#fff', .85 + .15 * ap(t, t > p ? p : m), 118) + (t > p ? bulle(330, 640, 330, 130, ['Hmm ?'], ap(t, p + .5), 0, 140, CREME, ENCRE, 70) : '') + VIG;
  },
  agenda(t, lt, T) {
    const p = T('plein') - .5, m = T('mardi') - .15, l = T('là') - .15, J = ['lun', 'mar', 'mer', 'jeu', 'ven'], co = ['#5f7bf0', '#2f9c8f', '#8a5fd0', '#d98452'];
    let s = ''; for (let j = 0; j < 5; j++) for (let h = 0; h < 5; h++) { const soir = j === 1 && h === 4, k = ap(t, p + (h * 5 + j) * .045, 2); if (!soir) s += G(-344 + j * 172, -205 + h * 138, k, 0, R(-76, -58, 152, 116, 18, co[(j * 3 + h) % 4]) + tx(['Réunion', 'Dossier', 'Appel', 'Bilan'][(j + h * 2) % 4], 0, 14, 36, '#fff')); }
    const x = -344 + 172, y = -205 + 4 * 138, z = doux((t - m) / .5);
    return fond('#ffcf5c') + rayons(t * 2, 540, 900, '#ffdc85') + G(mix(540, 590, z), mix(860, 925, z), mix(1, 1.13, z), -1, bord(R(-450, -400, 900, 860, 40, '#fff')) + R(-450, -400, 900, 110, 40, '#d6374f') + J.map((d, j) => tx(d, -344 + j * 172, -325, 54)).join('') + s + G(x, y, t > m ? 1 + .05 * Math.sin(t * 8) : 1, 0, R(-80, -62, 160, 124, 18, t > m ? '#ff5f78' : '#f1ecf9') + (t > l - .4 ? coeur(0, -14, .8 * ap(t, l - .4), '#fff') + tx('Toi', 0, 48, 42, '#fff') : '')))
      + titre(t < T('place') + .5 ? 'Il te fait de la place' : t < m ? "Plein jusqu'en mars" : 'Mardi soir : toi', 395, t < m ? '#fff' : OR, 1, 104) + VIG;
  },
  resto(t, lt, T) {
    const r = T('réunion') - .5, l = T('Lui') - .1, z = 1 + .18 * doux((t - l) / .5);
    return `<g transform="translate(380 900) scale(${z}) translate(-380 -900)">` + fond('#5b1f38') + R(-100, 1010, 1280, 300, 0, '#47172c') + [150, 540, 930].map((x, i) => R(x - 3, -50, 6, 560 + Math.sin(t + i) * 3, 0, '#2b0d1b') + C(x, 560, 180, 'url(#halo)') + `<path d="M${x - 60} 570 q0 -66 60 -66 t60 66z" fill="#f2b430"/>`).join('') + R(-100, 1300, 1280, 800, 0, '#300f1e')
      + lui(t, { x: 290, y: SOL, e: 1.16, exp: t > l ? 'malin' : 'sourire', regard: [1, t > r && t < l ? .7 : 0], md: [90, -270] }) + toi(t, { x: 800, y: SOL, e: 1.14, exp: t > r ? 'surpris' : 'joie', regard: [-1, t > r && t < l ? .7 : 0], mg: [-90, -270] })
      + `<path d="M230 1130 H860 L900 1420 H190z" fill="${CREME}"/><path d="M230 1130 H860 l8 54 H222z" fill="#fff"/>` + [350, 740].map(x => `<ellipse cx="${x}" cy="1160" rx="100" ry="24" fill="#d9cfe8"/><ellipse cx="${x}" cy="1156" rx="70" ry="15" fill="#f2b430"/><path d="M${x - 52} 1152 q52 -62 104 0z" fill="#ef6a5b"/>`).join('') + [455, 640].map(x => `<path d="M${x - 24} 1040 h48 q0 54 -24 58 q-24 -4 -24 -58z" fill="#fff" opacity=".55"/><path d="M${x - 20} 1062 h40 q-4 32 -20 34 q-16 -2 -20 -34z" fill="#d6374f"/>`.concat(R(x - 3, 1096, 6, 44, 0, '#fff', 'opacity=".7"'), R(x - 20, 1138, 40, 7, 3, '#fff', 'opacity=".7"'))).join('') + R(532, 1030, 24, 92, 8, '#ffe3a0') + `<path d="M544 ${980 + Math.sin(t * 12) * 4} q18 30 0 48 q-18 -18 0 -48z" fill="#ffcf5c"/>` + C(544, 1010, 130, 'url(#halo)') + '</g>'
      + G(540, 420, ap(t, r), -2, bord(R(-370, -110, 740, 220, 44, '#1c1433')) + C(-280, 0, 50, '#1f8f6a') + coche(-280, 0, 1.2) .replace('#1f8f6a', '#fff') + tx('Réunion', -200, -12, 54, '#a99bd6', { a: 'start' }) + tx('déplacée', -200, 58, 72, '#fff', { a: 'start' })) + VIG;
  },
  gateau(t, lt, T) {
    const a = T('entretien') - .5, b = T('prénom') - .2, c = T('gâteau') - .2, o = T('Toi,') - .15, p = T('Pas') - .1;
    if (t < o) return fond('#17544a') + rayons(t * 2, 540, 1000, '#1f6b5d') + lui(t, { x: 540, y: 1395, e: 1.1, exp: 'malin', regard: [t > c ? 0 : t > b ? .9 : -.7, -.8], mg: [-60, -250], md: [70, -430], pd: 1 }) + titre('Il retient tout', 400, OR, 1, 124)
      + fiche(262, 590, ap(t, a), -5, 'Jeudi, 10 h', 'Ton entretien', '#5f7bf0') + fiche(815, 575, ap(t, b), 4, 'Ta collègue', 'Inès', '#f2b430') + fiche(300, 1290, ap(t, c), 3, 'Tes 8 ans', 'Chocolat, rose', '#ef6a5b') + VIG;
    return fond('#f0a15e') + `<g opacity=".3">${[0, 1, 2, 3, 4, 5, 6].map(i => R(i * 170 - 60, -100, 85, 1400, 0, '#f7bd84')).join('')}</g>` + R(-100, 1270, 1280, 900, 0, '#a95f33') + [0, 1, 2, 3, 4, 5, 6].map(i => { const x = i * 180, y = 560 + 46 * Math.sin((i / 6) * Math.PI); return `<path d="M${x - 50} ${y} h100 l-50 96z" fill="${['#ef6a5b', '#5f7bf0', '#2f9c8f'][i % 3]}"/>`; }).join('') + ombreSol()
      + lui(t, { x: 300, y: SOL, e: 1.2, exp: t > p ? 'malin' : 'sourire', regard: [1, 0], md: [150, -255], mg: [40, -235] }) + toi(t, { x: 810, y: SOL, e: 1.16, exp: t > p ? 'joie' : 'surpris', regard: [-.8, .5], mg: [-90, -440], md: [90, -440], pg: -1, pd: 1, saut: t > p ? 34 * Math.abs(Math.sin((t - p) * 7)) * Math.exp(-(t - p) * 2) : 0 })
      + gateau(520, 1080, .9 + .1 * ap(t, o), t) + titre(t > p ? 'Lui, non.' : 'Tu avais oublié', 410, t > p ? OR : '#fff', .85 + .15 * ap(t, t > p ? p : o), 124) + VIG;
  },
  cartons(t, lt, T) { return demenagement(t, lt, T, 0); },
  cartons2(t, lt, T) { return demenagement(t, lt, T, 1); },
  calme(t, lt, T) {
    const p = T('patient,') - .1, m = T('Mais') - .15, q = T('crie') - .4;
    if (t < m) { const j = cl((t - p + .9) / 2.6), c = (a, b) => `opacity="${Math.abs(Math.sin(j * Math.PI * 2)) * b + a}"`;
      // Le jour et la nuit défilent, lui ne bouge pas.
      return fond('#5f9fe0') + `<rect x="-100" y="-100" width="1280" height="2120" fill="#1b1346" ${c(0, 1)}/>` + C(540 + Math.cos(j * 12.6 - 2.2) * 470, 1010 + Math.sin(j * 12.6 - 2.2) * 430, 78, '#ffcf5c') + C(540 - Math.cos(j * 12.6 - 2.2) * 470, 1010 - Math.sin(j * 12.6 - 2.2) * 430, 62, '#eef1ff') + `<path d="M-100 1240 Q280 1080 620 1230 T1180 1180 V2020 H-100z" fill="#2f8f6b"/>` + banc(540, SOL, 720) + lui(t * .5, { x: 540, y: SOL + 2, e: 1.08, assis: 1, ombre: 0, exp: t > p ? 'ferme' : 'sourire', mg: [-50, -210], md: [50, -210] })
        + titre(t > p - .4 ? 'Il est patient' : 'Calme, pas indifférent', 410, t > p - .4 ? OR : '#fff', 1, 120) + VIG; }
    return fond('#8a5fd0') + rayons(t, 540, 900, '#9a72db') + R(-100, 1290, 1280, 800, 0, '#4b2f86') + G(545, 700, 1, 11, bord(R(-210, 0, 420, 34, 8, '#a8683a')) + R(-170, -120, 46, 120, 5, '#ef6a5b') + R(-118, -150, 40, 150, 5, OR) + R(-72, -110, 50, 110, 5, '#2f9c8f') + C(110, -36, 36, '#d98452')) + toi(t, { x: 800, y: SOL, e: 1.16, exp: t > q ? 'surpris' : 'joie', regard: [-.8, 0], mg: t > q ? [-104, -190] : [-170, -460], pg: -1, rot: t > q ? 0 : Math.sin(t * 18) * 2 }) + lui(t, { x: 270, y: SOL, e: 1.2, exp: 'blase', regard: [t > q ? -.8 : .5, t > q ? .4 : 0], mg: [-100, -180], md: [100, -180] })
      + (t < q ? bulle(800, 440, 380, 150, ['Ha ha ha !'], ap(t, T('moques') - .2), 0, 170, '#fff', ENCRE, 70, 3) : bulle(270, 440, 240, 140, ['…'], ap(t, q), 0, 150, CREME, ENCRE, 110)) + VIG;
  },
  noir(t, lt, T) {
    const c = T('personne') - .2;
    return piece(t, clignote(t) * (t > c ? .5 : 1), 1) + canape(480, 1330, '#1f5a5c', '#184547', 760) + toi(t, { x: 640, y: 1404, e: .98, assis: 1, ombre: 0, exp: 'triste', regard: [t > c ? -1 : 1, t > c ? .2 : -.3], mg: [-50, -200], md: [50, -200] })
      // À sa place, il ne reste que l'écharpe.
      + G(300, 1215, 1, -4, `<path d="M-130 -10 Q0 -70 130 -10 L136 44 Q0 -12 -136 44z" fill="#f2b430"/><path d="M60 -16 l66 -4 l20 130 l-62 8z" fill="#d8921a"/><path d="M84 66 l60 -8 M87 90 l60 -8" stroke="#fff4dc" stroke-width="8"/>`) + `<rect x="-100" y="-100" width="1280" height="2120" fill="#0b0722" opacity="${.18 + .2 * doux((t - c) / 1)}"/>` + titre(t > c ? 'Personne.' : 'La lampe clignote', 420, t > c ? '#fff' : '#cfc4f2', .9 + .1 * ap(t, c), 112);
  },
  futur(t, lt, T) {
    const c = T('cinquième') - .2, f = T('parle') - .2;
    return fond('#1b1346') + rayons(t * 4, 540, 820, '#2b1f66') + etoiles(t, 50, 1300) + C(540, 800, 430, 'url(#halo)') + (t < f ? G(540, 960, .7 + .3 * ap(t, c - .2), Math.sin(t * 6) * 2, tx('5', 0, 0, 620, OR, { k: 't', p: OMB })) : lui(t, { x: 540, y: SOL, e: 1.18, exp: 'joie', parle: 1, regard: [0, -.3], mg: [-190, -420], md: [190, -420], pg: -1, pd: 1 }) + titre('Il parle de toi', 390, '#fff', .9 + .1 * ap(t, f), 112) + titre('au futur', 515, OR, .8 + .2 * ap(t, T('futur') - .1), 140)) + VIG;
  },
  balcon(t, lt, T) {
    const e = T('été') - .2, b = T('balcon') - 1, r = T('rire') - 1.6, s = T('Si') - .15, c = T('cœur') - .3;
    if (t < b) return fond('#5cc3dd') + C(820, 620, 120, '#ffe27a') + C(820, 620, 260, 'url(#halo)') + R(-100, 980, 1280, 260, 0, '#2b8fc4') + [0, 1, 2, 3].map(i => `<path d="M${-60 + i * 320 + Math.sin(t * 2 + i) * 20} ${1040 + i % 2 * 80} q40 -24 80 0 t80 0" stroke="#bfe9f5" stroke-width="9" fill="none" stroke-linecap="round"/>`).join('') + R(-100, 1200, 1280, 900, 0, '#f3d79a') + ombreSol() + G(150, 1330, 1, 0, R(-9, -640, 18, 640, 4, CREME) + `<path d="M-240 -600 Q0 -830 240 -600z" fill="#ef6a5b"/><path d="M-80 -612 Q0 -830 80 -612z" fill="#fff"/>`) + lui(t, { x: 400, y: SOL, e: 1.14, exp: 'joie', regard: [.9, 0], md: [130, -400], pd: 1 }) + toi(t, { x: 760, y: SOL, e: 1.12, exp: 'joie', regard: [-.9, 0] }) + bulle(540, 440, 640, 150, ['Cet été, on ira.'], ap(t, e), -60, 190, CREME, ENCRE, 76, -2) + VIG;
    const k = ease((t - b) / .9), co = t > s;
    return fond('#f08a5d') + `<rect x="-100" y="-100" width="1280" height="900" fill="#b0457b" opacity=".55"/>` + C(540, 900, 150, '#ffe27a') + C(540, 900, 420, 'url(#halo)') + immeubles(1180, '#6a2f6b', '#ffd98a', t, 12) + R(-100, 1290, 1280, 900, 0, '#4a2456')
      + lui(t, { x: mix(330, 395, co ? doux((t - s) / .6) : 0), y: SOL, e: 1.16, exp: t > c ? 'joie' : t > r && !co ? 'blase' : 'sourire', regard: [1, 0], md: co ? [150, -340] : [104, -210], mg: [-110, -210] }) + toi(t, { x: mix(760, 690, co ? doux((t - s) / .6) : 0), y: SOL, e: 1.13, exp: co ? 'joie' : 'surpris', regard: [-1, 0] })
      // Le balcon se dessine devant eux, barreau par barreau.
      + Array.from({ length: 12 }, (_, i) => { const q = cl(k * 13 - i); return R(-10 + i * 98, 1400 - 300 * q, 16, 300 * q, 4, '#2b1434'); }).join('') + R(-40, 1092, 1160 * k, 24, 8, '#2b1434') + [[120, '#3fae76'], [965, '#3fae76']].map(([x, g]) => G(x, 1100, ap(t, b + .8), 0, `<path d="M-56 0 h112 l-16 84 h-80z" fill="#d98452"/>` + C(0, -36, 42, g) + C(-36, -14, 30, g) + C(36, -14, 30, g) + C(0, -40, 14, '#ffb3c0') + C(-34, -18, 11, '#ffe27a') + C(34, -16, 11, '#ffb3c0'))).join('')
      + (t < r ? bulle(540, 440, 860, 150, ['Quand on aura un balcon'], ap(t, b), -140, 190, CREME, ENCRE, 62, -1) : !co ? titre('Jamais pour rire', 430, '#fff', .85 + .15 * ap(t, r), 118) : titre('Tu es dans ses plans', 410, '#fff', .9 + .1 * ap(t, s), 110))
      + (t > c ? coeur(540, 660 + Math.sin(t * 5) * 14, 3 * ap(t, c), '#ff5f78') : '') + VIG;
  },
  // La promesse de l'accueil du site : jamais un mois par signe, il dépend de la date de naissance.
  offre(t, lt, T) {
    const n = T('naissance') - .5, o = T('offert') - .1, l = T('lien') - .1, i = Math.floor(t * 9) % 12, MO = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre'];
    return fond('url(#nuit)') + etoiles(t, 60, 1900) + G(540, 850, 1 + .02 * Math.sin(t * 5), -1, bord(R(-370, -420, 740, 800, 54, CREME)) + tx("Ton mois de l'amour", 0, -300, 68, ENCRE, { k: 't' }) + tx('en 2027', 0, -215, 72, '#d6374f', { k: 'i' })
      + R(-280, -160, 560, 170, 30, '#2b1d63') + tx(t < n ? MO[i] : '? ? ?', 0, -46, 88, OR, { k: 't' }) + G(0, 95, ap(t, n), 0, R(-280, -50, 560, 100, 24, '#fff') + tx('Ta date de naissance', 0, 15, 48, ENCRE)) + G(0, 265, 1 + .07 * Math.sin(cl((t - o) / .35) * Math.PI), 0, R(-280, -70, 560, 140, 70, t > o ? '#1f8f6a' : '#d6374f') + tx(t > o ? "C'est offert" : 'Découvrir', 0, 22, 68, '#fff')))
      + titre(t > l ? 'Lien en bio' : 'Et toi ?', 340, OR, t > l ? .8 + .2 * ap(t, l) : 1, 150) + (t > l ? G(540, 1345, ap(t, l), 0, tx('ton2027.app', 0, 0, 84, CREME, { k: 't', p: OMB })) : '') + VIG;
  },
  question(t, lt, T) {
    const q = T('combien') - .2, n = Math.floor(cl((t - q) / 1.1) * 5.99), d = T('commentaire') - .6;
    return rue(t) + flocons(t, 45) + toi(t, { x: 750, y: SOL, e: 1.06, exp: 'joie', regard: [-.7, 0], mg: [-130, -330] }) + lui(t, { x: 360, y: SOL, e: 1.09, exp: t > q + 1 ? 'joie' : 'malin', regard: [t > q + 1 ? .8 : -.8, 0], md: [130, -330] }) + titre('Ton Capricorne ?', 330, '#fff', 1, 112)
      + [0, 1, 2, 3, 4].map(i => coeur(216 + i * 162, 495, 1.35 * (i < n ? .85 + .15 * ap(t, q + i * .2) : .85), i < n ? '#ff5f78' : '#4b3a86')).join('') + bulle(540, 618, 660, 112, ['Dis-le en commentaire'], ap(t, d), 0, 1, CREME, ENCRE, 56) + VIG;
  },
};
function demenagement(t, lt, T, deux) {
  const a = deux ? 0 : T('aller') - .6, r = deux ? 0 : T('rentrent') - .4, sort = deux ? 1 : ease((t - r) / 1.3), s = deux ? T("s'assoit") - .5 : 0, as = deux ? ease(lt / .7) : 0, q = deux ? T('commence') - .5 : 0;
  return fond('#6b7fb8') + R(-100, 1270, 1280, 900, 0, '#a06f48') + R(640, 560, 300, 710, 12, '#4d5f96') + R(664, 584, 252, 686, 8, sort > .2 && !deux ? '#ffe9a8' : '#8fa0d3') + C(890, 940, 13, OR) + R(110, 610, 300, 300, 10, '#eef1ff') + R(128, 628, 264, 264, 6, '#4a5b91') + Array.from({ length: 16 }, (_, i) => `<path d="M${140 + alea(i) * 240} ${640 + ((alea(i + 4) * 240 + t * 260) % 230)} l-6 22" stroke="#c6d2f5" stroke-width="5" stroke-linecap="round"/>`).join('')
    + carton(-30, 1330, 260, 210, 'Cuisine') + carton(10, 1120, 200, 160, 'Livres') + carton(820, 1340, 280, 210, 'Divers')
    + (deux ? '' : [0, 1].map(i => perso(t, { look: i ? 'ami' : 'fade', x: mix(655 + i * 225, 1250 + i * 225, sort), y: SOL - 10, e: 1.06, dec: i * 2, exp: 'joie', regard: [sort > .1 ? 1 : -.9, 0], mg: [-130, -470 + Math.sin(t * 11 + i) * 18], pg: -1, saut: sort > 0 && sort < 1 ? Math.abs(Math.sin(t * 9 + i)) * 16 : 0 })).join(''))
    + R(165, 1235, 660 * (deux ? 1 : .52), 165, 10, '#c98f57') + R(165, 1235, 660 * (deux ? 1 : .52), 26, 6, '#b27a45')
    + toi(t, { x: 335, y: 1440, e: 1.08, assis: 1, ombre: 0, exp: deux && t > q ? 'sourire' : 'triste', regard: [deux ? 1 : .6, deux ? 0 : .3], mg: [-50, -200], md: [50, -200] })
    + (deux ? lui(t, { x: mix(1220, 655, as), y: as < 1 ? SOL + 20 : 1440, e: 1.1, assis: as >= 1, ombre: 0, exp: 'sourire', regard: [-1, 0], parle: t > q && t < q + 1.5, mg: [-90, -215], md: [70, -210] }) : '')
    + (deux ? bulle(650, 520, 640, 200, ['On commence', 'par quoi ?'], ap(t, q), 30, 190, CREME, ENCRE, 76, -1) + (t < q ? titre('Lui, il reste', 410, OR, 1, 128) : '') : t > a ? bulle(770, 440, 480, 150, ['Ça va aller !'], ap(t, a) * (sort > .02 ? 0 : 1), 0, 170, '#fff', ENCRE, 72, 2) : titre("Quand c'est compliqué", 420, OR, 1, 104)) + VIG;
}
