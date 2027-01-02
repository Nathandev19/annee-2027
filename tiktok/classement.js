// Rend un classement de gen.html en vidéo finie, avec notre musique.
// Usage : node tiktok/classement.js v_page2027 SORTIE.mp4
const { chromium } = require("playwright");
const { spawn, execFileSync } = require("child_process");
const path = require("path");
const [post, sortie] = process.argv.slice(2);
const FPS = 30;
(async () => {
  const b = await chromium.launch({ args: ["--allow-file-access-from-files"] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await p.goto("file://" + path.join(__dirname, "gen.html"));
  await p.evaluate(() => document.fonts.ready);
  const duree = await p.evaluate((post) => window.rendre(post, 0, 0), post);
  const son = `/tmp/${post}.wav`;
  execFileSync("python3", [path.join(__dirname, "sons/musique_classement.py"), son, String(duree)]);
  const ff = spawn("ffmpeg", ["-v", "error", "-y", "-f", "image2pipe", "-c:v", "mjpeg", "-r", String(FPS), "-i", "-", "-i", son,
    "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-t", String(duree), "-movflags", "+faststart", sortie],
    { stdio: ["pipe", "inherit", "inherit"] });
  const fini = new Promise((ok, ko) => ff.on("close", (c) => (c ? ko(new Error("ffmpeg " + c)) : ok())));
  for (let f = 0; f < duree * FPS; f++) {
    await p.evaluate(([post, t]) => window.rendre(post, 0, t), [post, f / FPS]);
    const img = await p.screenshot({ type: "jpeg", quality: 92 });
    if (!ff.stdin.write(img)) await new Promise((r) => ff.stdin.once("drain", r));
  }
  ff.stdin.end();
  await fini;
  await b.close();
})().catch((e) => { console.error(e); process.exit(1); });
