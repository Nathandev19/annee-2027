// Images fixes de contrôle, une page : node planche.js MINUTAGE SORTIE.jpg t1,t2,... [colonnes]
const { chromium } = require('playwright'); const path = require('path'), fs = require('fs');
const [min, out, ts, col = 4] = process.argv.slice(2);
(async () => {
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] }), p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on('pageerror', e => console.log('ERREUR', e.message));
  await p.goto('file://' + path.join(__dirname, 'portrait.html')); await p.evaluate(m => charger(m), path.resolve(min));
  const im = []; for (const t of ts.split(',').map(Number)) { await p.evaluate(t => rendre(t), t); im.push('data:image/jpeg;base64,' + (await p.screenshot({ type: 'jpeg', quality: 85 })).toString('base64')); }
  const l = 480; await p.setViewportSize({ width: l * col, height: Math.ceil(im.length / col) * l * 16 / 9 | 0 });
  await p.setContent('<body style="margin:0;font-size:0">' + im.map(s => `<img src="${s}" width=${l}>`).join('')); await p.screenshot({ path: out, type: 'jpeg', quality: 85 }); await b.close();
})();
