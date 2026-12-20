// node rendu.js PLAN.json DOSSIER_IMAGES [t1,t2,... | debut-fin (numéros d'images)]
// Sert le disque en local (les modules ES ne marchent pas en file://) et filme image par image.
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path'), http = require('http');
const [plan, out, fixes] = process.argv.slice(2);
const TYPES = { '.js': 'text/javascript', '.html': 'text/html', '.json': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg' };
(async () => {
  fs.mkdirSync(out, { recursive: true });
  const srv = http.createServer((q, r) => { const f = decodeURIComponent(q.url.split('?')[0]); r.setHeader('Content-Type', TYPES[path.extname(f)] || 'application/octet-stream');
    fs.createReadStream(f).on('error', () => { r.statusCode = 404; r.end(); }).pipe(r); });
  await new Promise((ok) => srv.listen(0, '127.0.0.1', ok));
  const port = srv.address().port;
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on('pageerror', (e) => console.error('ERREUR PAGE', e.message));
  p.on('console', (m) => { if (m.type() === 'error') console.error('CONSOLE', m.text()); });
  await p.goto(`http://127.0.0.1:${port}${path.join(__dirname, 'studio.html')}`);
  await p.waitForFunction('window.pret', null, { timeout: 60000 });
  const duree = await p.evaluate((m) => window.charger(m), path.resolve(plan));
  await p.evaluate(() => document.fonts.load('900 70px Montserrat'));
  await p.evaluate(() => document.fonts.ready);
  const tout = Array.from({ length: Math.ceil(duree * 30) }, (_, f) => f / 30);
  const plage = fixes && fixes.includes('-') ? fixes.split('-').map(Number) : null;
  const temps = plage ? tout : fixes ? fixes.split(',').map(Number) : tout;
  const [d0, d1] = plage ? [plage[0], Math.min(plage[1], tout.length)] : [0, temps.length];
  for (let i = d0; i < d1; i++) {
    await p.evaluate((t) => window.rendre(t), temps[i]);
    await p.screenshot({ path: `${out}/${String(i).padStart(5, '0')}.jpg`, type: 'jpeg', quality: 88 });
  }
  await b.close(); srv.close();
})();
