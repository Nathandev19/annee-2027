# Musique originale des classements texte (piano feutré + violoncelle, 53 à la noire, mineur), sans droits à payer.
# Usage : python3 musique_classement.py SORTIE.wav DUREE
import sys, wave, numpy as np
out, D = sys.argv[1], float(sys.argv[2]); F = 44100; N = int((D + 4) * F); T = 1.125
rng = np.random.default_rng(3); hz = lambda m: 440 * 2 ** ((m - 69) / 12)
G = np.zeros((N, 2))
def pose(t, s, v, pan=0.):
    i = max(0, int(t * F)); s = s[:N - i]
    G[i:i + len(s), 0] += s * v * np.sqrt((1 - pan) / 2); G[i:i + len(s), 1] += s * v * np.sqrt((1 + pan) / 2)
def piano(m, d=4.5):
    t = np.arange(int(d * F)) / F; f = hz(m); s = 0
    for k in range(1, 9):  # partiels un peu étirés, comme une vraie corde
        s = s + np.sin(2 * np.pi * f * k * np.sqrt(1 + .0004 * k * k) * t) * np.exp(-t * (.7 + .55 * k) * (f / 262) ** .4) * np.exp(-.62 * (k - 1))
    return s * np.minimum(1, t / .006) * np.minimum(1, (d - t) / .3)
def cello(m, d):
    t = np.arange(int(d * F)) / F; f = hz(m); vib = .0045 * np.minimum(1, t / 1.2)
    ph = 2 * np.pi * np.cumsum(f * (1 + vib * np.sin(2 * np.pi * 5.1 * t))) / F; s = 0
    for k in range(1, 15):
        fk = f * k; corps = 1 / (1 + (fk / 1100) ** 2) + .35 * np.exp(-((fk - 420) / 160) ** 2)
        s = s + np.sin(k * ph + rng.uniform(0, 6.28)) / k * corps
    env = np.minimum(1, t / .55) * np.minimum(1, (d - t) / .8)
    return s * env * (1 + .06 * np.sin(2 * np.pi * .7 * t))
# Les accords changent avec les images : n°3 à 2,9 s, n°2 à 7,4 s, n°1 à 11,9 s (4 temps de 1,125 s par signe).
# (début en s, durée en temps, basse, accord, mélodie [(temps, note)], force)
PLAN = [(.0875, 2.5, 40, [52, 59, 64, 67], [(0, 71)], .8),
        (2.9, 2, 36, [55, 60, 64, 67], [(0, 76), (1.5, 74)], .72), (5.15, 2, 43, [55, 59, 62, 67], [(0, 71)], .76),
        (7.4, 2, 45, [52, 57, 60, 64], [(0, 76), (1.5, 78)], .85), (9.65, 2, 47, [54, 59, 62, 66], [(0, 74), (1, 78)], .92),
        (11.9, 2, 36, [55, 60, 64, 67], [(0, 79), (1, 78), (1.5, 74)], 1.), (14.15, 3, 40, [52, 59, 64, 67], [(0, 76)], .9)]
# Avec l'image de fin (20 s), un dernier accord arrive en même temps qu'elle.
if D > 18: PLAN[-1] = (14.15, 2, *PLAN[-1][2:]); PLAN.append((16.6, 3, 40, [52, 59, 64, 71], [(0, 79), (1, 76)], .85))
for i, (t0, nb, b, a, mel, force) in enumerate(PLAN):
    pose(t0, piano(b), .34 * force, -.2)
    for k in range(int(nb * 2)):
        n = [0, 1, 2, 3][k % 4]; pose(t0 + k * T / 2 + rng.uniform(0, .012), piano(a[n], 3), .16 * force * (1 if k % 4 == 0 else .75), -.25 + .15 * n)
    for q, m in mel: pose(t0 + q * T, piano(m), .30 * force, .2)
    pose(max(0, t0 - .15), cello(b + 12, nb * T + .8), .17 * force, .1)
    if i: pose(t0 - .1, cello(a[2], nb * T + .7), .09 * force, .35)
n = int(2.4 * F); t = np.arange(n) / F; R = np.zeros_like(G); L = 2 ** int(np.ceil(np.log2(N + n)))
for c in (0, 1):  # grande pièce sombre
    ir = np.convolve(rng.standard_normal(n), np.ones(9) / 9, "same") * np.exp(-t * 2.6) * np.minimum(1, t / .02); ir /= np.sqrt((ir ** 2).sum())
    R[:, c] = np.fft.irfft(np.fft.rfft(G[:, c], L) * np.fft.rfft(ir, L), L)[:N]
x = (G + .38 * R)[:int(D * F)]; f = int(1.0 * F); x[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.5; x[:200] *= np.linspace(0, 1, 200)[:, None]
x = np.tanh(x / np.abs(x).max() * 1.2) * .8
w = wave.open(out, "wb"); w.setparams((2, 2, F, 0, "NONE", "")); w.writeframes((x * 32767).astype("<i2").tobytes()); w.close()
