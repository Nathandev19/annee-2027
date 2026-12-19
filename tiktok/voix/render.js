// Vidéo voix off : node render.js MINUTAGE.json SORTIE_DOSSIER [t1,t2,... pour des images fixes]
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const [min, out, fixes, page] = process.argv.slice(2);
(async () => {
  fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.goto('file://' + (page ? path.resolve(page) : path.join(__dirname, 'anim.html')));
  const duree = await p.evaluate((m) => window.charger(m), path.resolve(min));
  await p.evaluate(() => document.fonts.ready);
  const temps = fixes ? fixes.split(',').map(Number) : Array.from({ length: Math.ceil(duree * 30) }, (_, f) => f / 30);
  for (let i = 0; i < temps.length; i++) {
    await p.evaluate((t) => window.rendre(t), temps[i]);
    await p.screenshot({ path: `${out}/${String(i).padStart(5, '0')}.jpg`, type: 'jpeg', quality: 88 });
  }
  await b.close();
})();
