const { chromium } = require('playwright');
const fs = require('fs');
const OUT = '/tmp/tk/out';
(async () => {
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await p.goto('file:///tmp/tk/gen.html');
  await p.evaluate(() => document.fonts.ready);
  const quoi = process.argv[2] || 'all';
  for (const post of ['chiffre', 'signes', 'produit']) {
    if (quoi !== 'all' && quoi !== post) continue;
    fs.mkdirSync(`${OUT}/${post}`, { recursive: true });
    const n = await p.evaluate(() => window.rendre('chiffre', 0, 99));
    const total = await p.evaluate((post) => window.rendre(post, 0, 99), post);
    for (let i = 0; i < total; i++) {
      await p.evaluate(([post, i]) => window.rendre(post, i, 99), [post, i]);
      await p.evaluate(() => Promise.all([...document.images].map(im => im.complete ? 0 : new Promise(r => im.onload = r))));
      await p.screenshot({ path: `${OUT}/${post}/${String(i + 1).padStart(2, '0')}.jpg`, type: 'jpeg', quality: 92 });
    }
  }
  for (const post of ['v_trois', 'v_chiffre', 'v_jaloux', 'v_couples', 'v_chance', 'v_tetus', 'v_fideles', 'v_explosifs', 'v_recompense', 'v_amour2027', 'v_argent2027', 'v_ex2027', 'v_lebon2027', 'v_quitter2027', 'v_mariage2027', 'v_secret2027', 'v_ami2027', 'v_vouloir2027', 'v_couple2027']) {
    if (quoi !== 'all' && quoi !== post && quoi !== 'videos') continue;
    const dir = `${OUT}/frames-${post}`; fs.mkdirSync(dir, { recursive: true });
    const duree = await p.evaluate((post) => window.rendre(post, 0, 0), post);
    const fps = 30;
    for (let f = 0; f < duree * fps; f++) {
      await p.evaluate(([post, t]) => window.rendre(post, 0, t), [post, f / fps]);
      await p.screenshot({ path: `${dir}/${String(f).padStart(4, '0')}.jpg`, type: 'jpeg', quality: 88 });
    }
  }
  await b.close();
})();
