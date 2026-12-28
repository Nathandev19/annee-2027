// Diaporama « pavé par signe » : node render.js [dossier_sortie]
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const OUT = process.argv[2] || '/tmp/pave';
(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.goto('file://' + path.join(__dirname, 'pave.html'));
  const n = await p.evaluate(() => window.charger());
  await p.evaluate(() => document.fonts.ready);
  for (let i = 0; i < n; i++) {
    const h = await p.evaluate((i) => window.rendre(i), i);
    await p.evaluate(() => document.fonts.ready);
    if (h > 1500) console.log('trop long', i, h);
    await p.screenshot({ path: `${OUT}/${String(i + 1).padStart(2, '0')}.jpg`, type: 'jpeg', quality: 92 });
  }
  await b.close();
})();
