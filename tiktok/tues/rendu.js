// SIGNE=lion choisit le signe (taureau par défaut).
// Vidéo : node rendu.js DOSSIER SORTIE.mp4   |   Images de contrôle : node rendu.js DOSSIER PLANCHE.jpg 1.5,8,12
// DOSSIER contient minutage.json et son.wav. Quatre morceaux en parallèle, collés sans réencoder.
const { chromium } = require('playwright'); const path = require('path'), fs = require('fs'), { spawn, execFileSync } = require('child_process');
const [W, out, ts] = process.argv.slice(2), IPS = 30, NB = +process.env.NB || 3;
(async () => {
  const D = JSON.parse(fs.readFileSync(`${W}/minutage.json`)).duree, n = Math.floor(D * IPS), b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const ouvrir = async () => { const p = await (await b.newContext({ viewport: { width: 1080, height: 1920 } })).newPage(); p.on('pageerror', e => console.log('ERREUR', e.message)); p.on('console', m => console.log(m.text())); await p.goto('file://' + path.join(__dirname, 'tues.html') + '?s=' + (process.env.SIGNE || 'taureau')); await p.evaluate(x => charger(x), path.resolve(W, 'minutage.json')); return p; };
  if (ts) {
    const p = await ouvrir(), im = [], l = 360, col = 5;
    for (const t of ts.split(',').map(Number)) { await p.evaluate(t => rendre(t), t); im.push('data:image/jpeg;base64,' + (await p.screenshot({ type: 'jpeg', quality: 85 })).toString('base64')); }
    await p.setViewportSize({ width: l * col, height: Math.ceil(im.length / col) * l * 16 / 9 | 0 }); await p.setContent('<body style="margin:0;font-size:0">' + im.map(s => `<img src="${s}" width=${l}>`).join('')); await p.screenshot({ path: out, type: 'jpeg', quality: 88 }); return b.close();
  }
  await Promise.all(Array.from({ length: NB }, async (_, m) => {
    const p = await ouvrir(), f = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-r', IPS, '-i', '-', '-c:v', 'libx264', '-preset', 'fast', '-crf', '19', '-pix_fmt', 'yuv420p', '-vf', 'scale=out_range=tv:out_color_matrix=bt709', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', `${W}/m${m}.mp4`], { stdio: ['pipe', 'inherit', 'inherit'] });
    for (let i = Math.floor(n * m / NB); i < Math.floor(n * (m + 1) / NB); i++) { await p.evaluate(t => rendre(t), i / IPS); if (!f.stdin.write(await p.screenshot({ type: 'jpeg', quality: 93 }))) await new Promise(r => f.stdin.once('drain', r)); }
    f.stdin.end(); await new Promise(r => f.on('close', r));
  })); await b.close();
  fs.writeFileSync(`${W}/liste.txt`, Array.from({ length: NB }, (_, m) => `file 'm${m}.mp4'`).join('\n'));
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'concat', '-i', `${W}/liste.txt`, '-i', `${W}/son.wav`, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', out]);
})();
