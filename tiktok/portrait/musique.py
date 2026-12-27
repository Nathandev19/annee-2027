# Petit fond musical original (cordes pincées, marimba, basse, claquements), sans droits à payer : python3 musique.py SORTIE.wav DUREE
import sys, numpy as np, wave
out, D = sys.argv[1], float(sys.argv[2]); F = 44100; N = int((D + 2) * F); g = np.zeros(N); dr = np.zeros(N); rng = np.random.default_rng(7)
T = 60 / 112; hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def pose(b, t, s, v):
    i = int(t * F)
    if i < N: s = s[:N - i]; b[i:i + len(s)] += s * v
def pince(m, d=.5):
    n = int(d * F); t = np.arange(n) / F; f = hz(m)
    return sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (7 + 5 * k)) / k ** 1.3 for k in range(1, 7)) * np.minimum(1, t * 600)
def marimba(m, d=.7):
    t = np.arange(int(d * F)) / F; f = hz(m)
    return (np.sin(2 * np.pi * f * t) * np.exp(-t * 7) + .35 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 22)) * np.minimum(1, t * 900)
def basse(m, d=.42):
    t = np.arange(int(d * F)) / F; f = hz(m); return (np.sin(2 * np.pi * f * t) + .3 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 5) * np.minimum(1, t * 300)
def clac():
    t = np.arange(int(.09 * F)) / F; b = rng.standard_normal(len(t)); b = np.diff(b, prepend=0); return (b * .3 + np.sin(2 * np.pi * 1900 * t)) * np.exp(-t * 75)
def shaker():
    t = np.arange(int(.05 * F)) / F; return np.diff(rng.standard_normal(len(t)), prepend=0) * np.sin(np.pi * t / .05) ** 2
# Fa, ré mineur, si bémol, do ; puis une variante pour ne pas tourner en rond.
A = [(53, [65, 69, 72]), (50, [65, 69, 74]), (46, [65, 70, 74]), (48, [64, 67, 72])]; B = [(46, [65, 70, 74]), (48, [64, 67, 72]), (45, [64, 69, 72]), (50, [65, 69, 74])]
mel = [[(0, 77), (.75, 76), (1.5, 72), (2.5, 74)], [(0, 77), (1, 74), (1.75, 72), (3, 69)], [(.5, 74), (1.25, 77), (2, 79), (3, 77)], [(0, 76), (.75, 74), (1.5, 72), (3, 67)]]
mes = 0; t0 = 0.0
while t0 < D:
    bas, acc = (A if (mes // 4) % 3 != 2 else B)[mes % 4]
    for b, v in ((0, 1), (1.5, .6), (2, .8), (3.5, .5)): pose(g, t0 + b * T, basse(bas - 12 if bas > 50 else bas), .42 * v)
    for k in range(4): pose(g, t0 + (k + .5) * T, sum(pince(a) for a in acc), .10)
    for k in range(8): pose(dr, t0 + k * T / 2, shaker(), .035 if k % 2 else .02)
    pose(dr, t0 + T, clac(), .09); pose(dr, t0 + 3 * T, clac(), .09)
    if (mes // 4) % 2 == 1 or mes % 4 == 3:
        for b, m in mel[mes % 4]: pose(g, t0 + b * T, marimba(m), .16)
    mes += 1; t0 += 4 * T
x = g + dr; e = np.zeros(N); r = int(.031 * F)
for k in range(1, 6): e[r * k:] += x[:-r * k] * .28 ** k  # petite pièce, pour lier les notes
x = (x + e)[:int(D * F)]; f = int(1.2 * F); x[-f:] *= np.linspace(1, 0, f); x = np.tanh(x / np.abs(x).max() * 1.1) * .8
w = wave.open(out, "wb"); w.setparams((1, 2, F, 0, "NONE", "")); w.writeframes((x * 32767).astype("<i2").tobytes()); w.close()
