// node rendu.js PLAN.json DOSSIER_IMAGES [t1,t2,... | debut-fin (numéros d'images)]
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const [plan, out, fixes] = process.argv.slice(2);
(async () => {
  fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on('pageerror', (e) => console.error('ERREUR PAGE', e.message));
  await p.goto('file://' + path.join(__dirname, 'studio.html'));
  const duree = await p.evaluate((m) => window.charger(m), path.resolve(plan));
  await p.evaluate(() => document.fonts.ready);
  const tout = Array.from({ length: Math.ceil(duree * 30) }, (_, f) => f / 30);
  const plage = fixes && fixes.includes('-') ? fixes.split('-').map(Number) : null;
  const temps = plage ? tout : fixes ? fixes.split(',').map(Number) : tout;
  const [d0, d1] = plage ? [plage[0], Math.min(plage[1], tout.length)] : [0, temps.length];
  for (let i = d0; i < d1; i++) {
    await p.evaluate((t) => window.rendre(t), temps[i]);
    await p.screenshot({ path: `${out}/${String(i).padStart(5, '0')}.jpg`, type: 'jpeg', quality: 88 });
  }
  await b.close();
})();
