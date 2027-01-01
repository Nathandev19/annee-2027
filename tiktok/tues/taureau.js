// Notre taureau : salopette en jean, tee-shirt crème, pâquerette sur l'oreille. Origine entre les pieds, 1 unité = 1 pixel, environ 800 de haut.
const ROUX = '#c2603a', ROUX2 = '#a24a2a', MUSEAU = '#ffb3a1', JEAN = '#3e6fb0', CORNE = '#fff0cf';
function tete(t, o = {}) {
  const e = o.exp || 'sourire', [rx, ry] = o.regard || [0, 0], X = rx * 16, Y = ry * 10, cligne = (t + (o.dec || .4)) % 3.1 < .1; let s = '';
  s += P('M-88 -112 C-150 -120 -226 -150 -214 -262 C-176 -214 -130 -196 -52 -182z', CORNE) + P('M88 -112 C150 -120 226 -150 214 -262 C176 -214 130 -196 52 -182z', CORNE);
  s += L('M-176 -178 l22 -26 M176 -178 l-22 -26', '#d9b98a', 9);
  s += G(-118, -70, 1, sin(t, 3) * 4, P('M10 -26 Q-70 -70 -124 -20 Q-80 36 10 22z', ROUX) + P('M-10 -12 Q-58 -36 -92 -12 Q-60 14 -10 10z', MUSEAU, 0)) + G(118, -70, 1, -sin(t, 3) * 4, P('M-10 -26 Q70 -70 124 -20 Q80 36 -10 22z', ROUX) + P('M10 -12 Q58 -36 92 -12 Q60 14 10 10z', MUSEAU, 0));
  s += P('M-122 -130 Q-118 -196 0 -196 Q118 -196 122 -130 Q128 -20 96 60 Q60 122 0 122 Q-60 122 -96 60 Q-128 -20 -122 -130z', ROUX);
  s += `<path d="M-26 -190 Q-34 -60 -20 0 H20 Q34 -60 26 -190z" fill="#e79a6a" opacity=".75"/>`;
  s += E(X * .5, 62 + Y * .5, 108, 66, MUSEAU) + E(X * .5 - 42, 46 + Y * .5, 15, 20, '#8e3a3a', 0) + E(X * .5 + 42, 46 + Y * .5, 15, 20, '#8e3a3a', 0);
  const bx = X * .5, by = 88 + Y * .5;
  if (o.parle) { const k = 5 + 17 * Math.abs(sin(t, 13) * sin(t, 5.3, 1)); s += E(bx, by + 8, 26, k, '#7a1f33', 7); }
  else if (e === 'joie') s += P(`M${bx - 42} ${by - 2} h84 q-6 42 -42 42 t-42 -42z`, '#7a1f33', 7) + `<path d="M${bx - 18} ${by + 30} q18 -18 36 0 q-18 14 -36 0z" fill="#ff7c8d"/>`;
  else if (e === 'surpris') s += E(bx, by + 12, 17, 20, '#7a1f33', 7);
  else if (e === 'fache') s += L(`M${bx - 34} ${by + 18} q34 -26 68 0`, ENCRE, 9);
  else if (e === 'triste') s += L(`M${bx - 26} ${by + 18} q26 -18 52 0`, ENCRE, 9);
  else if (e === 'blase') s += L(`M${bx - 30} ${by + 8} h60`, ENCRE, 9);
  else s += L(`M${bx - 32} ${by} q${e === 'malin' ? 44 : 32} 28 ${e === 'malin' ? 72 : 64} ${e === 'malin' ? -10 : 0}`, ENCRE, 9);
  // Anneau au museau, sous les narines.
  s += L(`M${bx - 20} ${52 + Y * .5} q-6 34 20 34 t20 -34`, ENCRE, 18) + L(`M${bx - 20} ${52 + Y * .5} q-6 34 20 34 t20 -34`, OR, 9);
  for (const c of [-1, 1]) {
    const x = c * 54 + X * .6, y = -58 + Y;
    if (e === 'joie' && !o.ouverts) s += L(`M${x - 30} ${y + 8} q30 -42 60 0`, ENCRE, 11);
    else if (e === 'dort' || cligne) s += L(`M${x - 30} ${y} q30 26 60 0`, ENCRE, 11);
    else {
      const g = e === 'surpris' ? 1.2 : 1;
      s += E(x, y, 31 * g, 36 * g, '#fff', 8) + C(x + rx * 11, y + 3 + ry * 11, 19, '#35200f', 0) + C(x + rx * 11 + 7, y - 5 + ry * 11, 7, '#fff', 0);
      if (e === 'blase' || e === 'triste' || e === 'fache') s += P(`M${x - 36} ${y - 42} h72 v${e === 'blase' ? 40 : 26} l-72 ${0}z`, ROUX, 0) + L(`M${x - 33} ${y - (e === 'blase' ? 2 : 16) + (e === 'fache' ? c * -9 : 0)} L${x + 33} ${y - (e === 'blase' ? 2 : 16) + (e === 'fache' ? c * 9 - 0 : 0)}`, ENCRE, 9);
    }
    const inc = { fache: c * -20, triste: c * 16, malin: c > 0 ? 8 : -4 }[e] || c * 3, h = { surpris: -124, joie: -112, malin: c > 0 ? -120 : -102 }[e] || -106;
    s += L(`M${x - 28} ${h + Y - inc * .7} L${x + 28} ${h + Y + inc * .7}`, '#5b2412', 15);
    s += E(c * 92 + X * .3, -6, 20, 13, '#ff7e5f', 0);
  }
  // Mèche
  s += P('M-58 -186 Q-44 -236 0 -214 Q30 -246 62 -190 Q50 -142 26 -158 Q12 -124 -8 -156 Q-36 -132 -58 -186z', '#5b2412', 9);
  return s + (o.sansFleur ? '' : paquerette(-128, -116, .44, -12));
}
function bras(ex, ey, mx, my, pli) {
  const S = 128; let dx = mx - ex, dy = my - ey, d = Math.hypot(dx, dy) || 1;
  if (d > 2 * S - 2) { const k = (2 * S - 2) / d; mx = ex + dx * k; my = ey + dy * k; dx = mx - ex; dy = my - ey; d = 2 * S - 2; }
  const h = Math.sqrt(S * S - d * d / 4), cx = ex + dx / 2 + pli * h * -dy / d, cy = ey + dy / 2 + pli * h * dx / d, d1 = `M${ex} ${ey} Q${cx} ${cy} ${mx} ${my}`;
  return L(d1, ENCRE, 72) + L(d1, ROUX, 52) + L(`M${ex} ${ey} Q${mix(ex, cx, .45)} ${mix(ey, cy, .45)} ${mix(mix(ex, cx, .42), mix(cx, mx, .42), .42)} ${mix(mix(ey, cy, .42), mix(cy, my, .42), .42)}`, CREME, 54) + C(mx, my, 35, '#5b2412', 9) + L(`M${mx} ${my + 4} v24`, '#2d1008', 7);
}
// o : x, y, e (taille), exp, regard, mg / md (mains), pg / pd (sens du coude), parle, assis, rot, devant, derriere, teteRot
function taureau(t, o) {
  const resp = sin(t, 2.6) * 4, mg = o.mg || [-168, -196], md = o.md || [168, -196];
  const jambes = o.assis ? '' : R(-86, -130, 70, 124, 20, JEAN) + R(16, -130, 70, 124, 20, JEAN) + P('M-98 4 Q-98 -34 -52 -34 Q-10 -34 -10 4z M10 4 Q10 -34 52 -34 Q98 -34 98 4z', '#5b2412');
  const corps = P('M-132 -110 Q-150 -330 -78 -372 H78 Q150 -330 132 -110 Q0 -84 -132 -110z', CREME) + P('M-136 -108 Q-142 -190 -128 -240 H-76 V-310 H76 V-240 H128 Q142 -190 136 -108 Q0 -80 -136 -108z', JEAN) + R(-42, -286, 84, 66, 12, '#5687c9', 7) + L('M-70 -306 L-88 -364 M70 -306 L88 -364', ENCRE, 34) + L('M-70 -306 L-88 -364 M70 -306 L88 -364', JEAN, 18) + C(-66, -292, 12, OR, 6) + C(66, -292, 12, OR, 6);
  const bg = o.mg !== 0 ? bras(-112, -318 - resp * .5, mg[0], mg[1], o.pg ?? 1) : '', bd = bras(112, -318 - resp * .5, md[0], md[1], o.pd ?? -1);
  return `<g transform="translate(${o.x} ${o.y}) rotate(${o.rot || 0}) scale(${o.e || 1})">` + (o.assis || o.rot ? '' : `<ellipse cx="0" cy="4" rx="190" ry="26" fill="${ENCRE}" opacity=".3"/>`) + (o.derriere || '') + P(`M120 -150 Q${210 + sin(t, 4) * 20} -170 ${206 + sin(t, 4) * 30} -270`, 'none', 20) + C(206 + sin(t, 4) * 30, -278, 24, '#5b2412', 8) + jambes + corps + (o.brasDerriere ? bg + bd : '') + `<g transform="translate(0 ${-440 - resp}) rotate(${o.teteRot ?? sin(t, 1.7) * 2})">${tete(t, o)}</g>` + (o.brasDerriere ? '' : bg + bd) + (o.devant || '') + '</g>';
}
