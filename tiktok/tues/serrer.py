# Raccourcit les vrais silences de plus de GARDE s, et décale les mots d'autant : python3 serrer.py DOSSIER [GARDE]
import sys, json, subprocess, re, numpy as np, wave
W = sys.argv[1]; G = float(sys.argv[2]) if len(sys.argv) > 2 else .26
M = json.load(open(f"{W}/minutage.json"))
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", f"{W}/voix.wav", "-af", "silencedetect=-50dB:d=0.3", "-f", "null", "-"], capture_output=True, text=True).stderr
S = list(zip(map(float, re.findall(r"silence_start: ([\d.]+)", r)), map(float, re.findall(r"silence_end: ([\d.]+)", r))))
S = [(a + G / 2, b - G / 2) for a, b in S if b < M["duree"] - .05 and b - a > G]
w = wave.open(f"{W}/voix.wav"); F = w.getframerate(); ch = w.getnchannels(); x = np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, ch).astype(float)
m, p, f = [], 0, int(.005 * F)
for a, b in S + [(len(x) / F, len(x) / F)]:
    q = x[p:int(a * F)].copy(); k = np.linspace(0, 1, f)[:, None]
    if p: q[:f] *= k
    q[-f:] *= k[::-1]; m.append(q); p = int(b * F)
y = np.concatenate(m); o = wave.open(f"{W}/voix.wav", "wb"); o.setparams((ch, 2, F, 0, "NONE", "")); o.writeframes(y.astype("<i2").tobytes()); o.close()
dec = lambda t: t - sum(min(max(t - a, 0), b - a) for a, b in S)
for z in M["mots"]: z["a"], z["b"] = round(dec(z["a"]), 3), round(dec(z["b"]), 3)
M["duree"] = round(len(y) / F, 2); json.dump(M, open(f"{W}/minutage.json", "w"), ensure_ascii=False); print("coupes", len(S), "durée", M["duree"])
