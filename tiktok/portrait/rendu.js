// Rendu complet : node rendu.js DOSSIER SORTIE.mp4 (minutage.json et son.wav dans DOSSIER). Quatre morceaux en parallèle, collés sans réencoder.
const { chromium } = require('playwright'); const path = require('path'), fs = require('fs'), { spawn, execFileSync } = require('child_process');
const [W, out] = process.argv.slice(2), IPS = 30, NB = 4;
(async () => {
  const D = JSON.parse(fs.readFileSync(`${W}/minutage.json`)).duree, n = Math.floor(D * IPS), b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  await Promise.all(Array.from({ length: NB }, async (_, m) => {
    const p = await (await b.newContext({ viewport: { width: 1080, height: 1920 } })).newPage(); p.on('pageerror', e => { throw e; });
    await p.goto('file://' + path.join(__dirname, 'portrait.html')); await p.evaluate(x => charger(x), path.resolve(W, 'minutage.json'));
    const f = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-r', IPS, '-i', '-', '-c:v', 'libx264', '-preset', 'fast', '-crf', '17', '-pix_fmt', 'yuv420p', '-vf', 'scale=out_range=tv:out_color_matrix=bt709', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', `${W}/m${m}.mp4`], { stdio: ['pipe', 'inherit', 'inherit'] });
    for (let i = Math.floor(n * m / NB); i < Math.floor(n * (m + 1) / NB); i++) { await p.evaluate(t => rendre(t), i / IPS); if (!f.stdin.write(await p.screenshot({ type: 'jpeg', quality: 94 }))) await new Promise(r => f.stdin.once('drain', r)); }
    f.stdin.end(); await new Promise(r => f.on('close', r));
  })); await b.close();
  fs.writeFileSync(`${W}/liste.txt`, Array.from({ length: NB }, (_, m) => `file 'm${m}.mp4'`).join('\n'));
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'concat', '-i', `${W}/liste.txt`, '-i', `${W}/son.wav`, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out]);
})();
