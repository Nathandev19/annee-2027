# Fond doux et original (cordes pincées, piano feutré, basse, souffle), sans droits à payer : python3 musique.py MINUTAGE.json SORTIE.wav
# La musique suit l'histoire : elle se vide pour la scène « noir », puis revient plus pleine pour la cinquième preuve.
import sys, json, wave, numpy as np
M = json.load(open(sys.argv[1])); D = M["duree"]; F = 44100; N = int((D + 4) * F); T = 60 / M.get("tempo", 92); rng = np.random.default_rng(11)
Q = {s["id"]: (s["a"], s["b"]) for s in M["scenes"]}; g = np.zeros(N); hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def pose(t, s, v):
    i = max(0, int(t * F)); s = s[:max(0, N - i)]; g[i:i + len(s)] += s * v
def corde(m, d=1.1):
    t = np.arange(int(d * F)) / F; f = hz(m)
    return sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (3.2 + 3 * k)) / k ** 1.5 for k in range(1, 7)) * np.minimum(1, t * 400) * np.minimum(1, (d - t) / .1)
def piano(m, d=3.2):
    t = np.arange(int(d * F)) / F; f = hz(m)
    return sum(np.sin(2 * np.pi * f * k * np.sqrt(1 + .0004 * k * k) * t) * np.exp(-t * (.9 + .6 * k) - .7 * (k - 1)) for k in range(1, 7)) * np.minimum(1, t / .008) * np.minimum(1, (d - t) / .3)
def basse(m, d=1.2):
    t = np.arange(int(d * F)) / F; f = hz(m); return (np.sin(2 * np.pi * f * t) + .25 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 2.2) * np.minimum(1, t * 200) * np.minimum(1, (d - t) / .1)
def balai():
    t = np.arange(int(.12 * F)) / F; return np.diff(rng.standard_normal(len(t)), prepend=0) * np.sin(np.pi * t / .12) ** 2
A = [(43, [59, 62, 67, 71]), (40, [59, 64, 67, 71]), (36, [60, 64, 67, 72]), (38, [57, 62, 66, 69])]  # sol, mi m, do, ré
B = [(36, [60, 64, 67, 74]), (38, [57, 62, 66, 69]), (47 - 12, [59, 62, 66, 71]), (40, [59, 64, 67, 71])]
MEL = [[(0, 79), (1.5, 78), (2, 74)], [(0, 76), (2.5, 71)], [(.5, 72), (1.5, 74), (2, 76)], [(0, 74), (2, 78), (3, 81)]]
# Un autre texte que le Capricorne donne lui-même son passage dépouillé et son retour plus plein.
V = M.get("vide") or [Q["calme"][0] + 3.6, Q["noir"][1] - .4]; H = M.get("haut") or Q["futur"][0] - .5
t0 = 0.; n = 0
while t0 < D:
    vide = V[0] < t0 + 2 * T < V[1]; haut = t0 > H
    b, a = (B if (n // 4) % 3 == 2 else A)[n % 4]
    if vide:
        for k, m in enumerate((64, 67, 71)): pose(t0 + k * T, piano(m), .3)
    else:
        pose(t0, basse(b), .5); pose(t0 + 2.5 * T, basse(b), .3)
        for k in range(8): pose(t0 + k * T / 2 + rng.uniform(0, .008), corde(a[[0, 2, 1, 3, 2, 1, 3, 2][k]]), .2 if k % 4 == 0 else .14)
        for k in range(4): pose(t0 + (k + .5) * T, balai(), .03)
        if (n // 4) % 2 or haut:
            for q, m in MEL[n % 4]: pose(t0 + q * T, piano(m), .26 if haut else .18)
    n += 1; t0 += 4 * T
m = int(1.8 * F); t = np.arange(m) / F; ir = np.convolve(rng.standard_normal(m), np.ones(7) / 7, "same") * np.exp(-t * 3.2) * np.minimum(1, t / .015); ir /= np.sqrt((ir ** 2).sum())
L = 2 ** int(np.ceil(np.log2(N + m))); r = np.fft.irfft(np.fft.rfft(g, L) * np.fft.rfft(ir, L), L)[:N]
x = (g + .3 * r)[:int(D * F)]; f = int(.35 * F); x[-f:] *= np.linspace(1, 0, f); x = np.tanh(x / np.abs(x).max() * 1.2) * .8
w = wave.open(sys.argv[2], "wb"); w.setparams((1, 2, F, 0, "NONE", "")); w.writeframes((x * 32767).astype("<i2").tobytes()); w.close()
