# Palette d'effets sonores doux, accordés sur la nappe de piano (do ré mi sol la) : python3 doux.py [DOSSIER]
# Règles tirées de la comparaison avec les comptes de référence (26 déc) : l'énergie d'un effet doit se trouver entre 400 Hz et 4 kHz
# (un coup à 100 Hz sonne comme un pas, un tintement à 8 kHz perce l'oreille), l'attaque dure au moins 3 ms, la note retombe vite.
# Sons produits : bloop (bulle), note (kalimba, do5), etiquette, tinte2, clin2, lueur2, scintille2, eclosion2, clignote2, question2, oups2,
# coeur2, souffle3 (montant), souffle4 (descendant).
import sys, os, wave, subprocess, numpy as np
SR = 44100
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
DO4 = 261.63
def hz(demi, base=DO4): return base * 2 ** (demi / 12)      # demi-tons au-dessus du do4
PENTA = [0, 2, 4, 7, 9]
rng = np.random.default_rng(7)


def temps(d): return np.arange(int(d * SR)) / SR
def attaque(t, ms): return 0.5 - 0.5 * np.cos(np.pi * np.clip(t / (ms / 1000), 0, 1))


def kalimba(f, d=0.7, tau=0.17, att=5):
    t = temps(d)
    s = np.sin(2 * np.pi * f * t) + 0.22 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t / 0.05) + 0.05 * np.sin(2 * np.pi * 5.4 * f * t) * np.exp(-t / 0.018)
    return s * attaque(t, att) * np.exp(-t / tau)


def cloche(f, d=1.2, tau=0.32, att=4):
    t = temps(d)
    s = np.sin(2 * np.pi * f * t) + 0.28 * np.sin(2 * np.pi * 2.76 * f * t) * np.exp(-t / (tau * 0.45)) + 0.1 * np.sin(2 * np.pi * 5.4 * f * t) * np.exp(-t / (tau * 0.2))
    return s * attaque(t, att) * np.exp(-t / tau)


def bloop(f0=520, f1=1040, d=0.26, glisse=0.075, tau=0.06):
    t = temps(d); f = f0 * (f1 / f0) ** np.clip(t / glisse, 0, 1); ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) + 0.14 * np.sin(2 * ph)) * attaque(t, 7) * np.exp(-np.maximum(0, t - 0.02) / tau)


def souffle(d=0.6, f_a=450, f_b=2400, f_c=900, q=1.1):
    """Bruit filtré dont la fréquence glisse (filtre à variable d'état) : un souffle d'air, sans grave ni sifflement."""
    n = int(d * SR); x = rng.standard_normal(n); t = np.arange(n) / n
    fc = np.where(t < 0.55, f_a * (f_b / f_a) ** (t / 0.55), f_b * (f_c / f_b) ** ((t - 0.55) / 0.45))
    y = np.zeros(n); bas = bande = 0.0
    for i in range(n):
        g = 2 * np.sin(np.pi * fc[i] / SR); haut = x[i] - bas - bande / q; bande += g * haut; bas += g * bande; y[i] = bande
    return y * np.sin(np.pi * t ** 0.8) ** 2


def place(pistes, d):
    """Additionne des sons à des instants donnés : [(instant, signal, gain), ...]."""
    s = np.zeros(int(d * SR))
    for t0, x, g in pistes:
        i = int(t0 * SR); x = x[:max(0, len(s) - i)]; s[i:i + len(x)] += g * x
    return s


def salle(x, wet=0.12, tau=0.22, d=0.7):
    """Petite réverbération (bruit qui décroît, filtré) pour arrondir les notes."""
    t = temps(d); ir = rng.standard_normal(len(t)) * np.exp(-t / tau); ir = np.convolve(ir, np.ones(24) / 24, 'same'); ir /= np.sqrt((ir ** 2).sum())
    return np.concatenate([x, np.zeros(len(ir) - 1)]) + wet * np.convolve(x, ir)


def ecrit(nom, x, crete=0.7, fondu=0.05):
    x = np.asarray(x, float); n = int(fondu * SR); x[-n:] *= np.linspace(1, 0, n); x = x / np.abs(x).max() * crete
    st = np.stack([x, x], 1); f = os.path.join(OUT, nom + '.wav'); w = wave.open(f, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype('<i2').tobytes()); w.close()
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f, '-b:a', '160k', os.path.join(OUT, nom + '.mp3')], check=True); os.remove(f)   # mp3 : 40 ko par son
    print('ok', nom, f'{len(x) / SR:.2f} s')


ecrit('bloop', salle(bloop(), 0.06, 0.12, 0.35))                                                   # bulle ronde
ecrit('note', salle(kalimba(hz(12)), 0.1))                                                          # do5, à transposer avec "ton"
ecrit('etiquette', salle(place([(0, kalimba(hz(7), 0.6, 0.14), 1.0), (0.07, kalimba(hz(14), 0.6, 0.16), 0.9)], 0.8), 0.1))   # sol4 puis ré5 : une étiquette se pose
ecrit('tinte2', salle(cloche(hz(31), 1.2, 0.34), 0.14))                                             # sol6
ecrit('clin2', salle(place([(0, cloche(hz(40), 0.8, 0.16), 0.8), (0.06, cloche(hz(45), 0.9, 0.22), 1.0)], 1.0), 0.14))        # mi7 puis la7 : un éclat
ecrit('lueur2', salle(place([(0, cloche(hz(28), 1.0, 0.3, 30), 0.8), (0.16, cloche(hz(31), 1.2, 0.4, 30), 1.0)], 1.5), 0.2, 0.3, 0.9))  # mi6 puis sol6, attaques lentes
notes = [31, 33, 36, 38, 40, 43, 45]                                                                 # sol6 à la7
ecrit('scintille2', salle(place([(k * 0.055 + rng.uniform(0, 0.015), cloche(hz(notes[int(rng.integers(0, 7))]), 0.7, 0.2), 0.9 - 0.06 * k) for k in range(10)], 1.4), 0.2, 0.3, 0.9))
t = temps(3.0); nappe = sum(np.sin(2 * np.pi * hz(n) * t + rng.uniform(0, 6)) * (0.8 if n < 12 else 0.5) for n in (0, 4, 7, 12, 14, 19)) * attaque(t, 700) * np.exp(-np.maximum(0, t - 1.6) / 0.6)
montee = place([(0.25 + k * 0.11, cloche(hz(n), 1.0, 0.3), 0.5 + 0.05 * k) for k, n in enumerate((24, 28, 31, 36, 40, 43, 48))], 3.0)
ecrit('eclosion2', salle(0.5 * nappe / np.abs(nappe).max() + montee / np.abs(montee).max(), 0.2, 0.35, 1.0))                 # la lanterne s'embrase : nappe + montée de clochettes
ecrit('clignote2', salle(place([(t0, cloche(hz(n), 0.6, 0.14, 8), g) for t0, n, g in ((0.0, 28, 0.9), (0.28, 31, 0.7), (0.5, 28, 0.8), (0.86, 33, 0.7), (1.1, 31, 0.8), (1.5, 28, 0.6), (1.74, 33, 0.7), (2.05, 31, 0.5))], 2.5), 0.14))
ecrit('question2', salle(place([(0, kalimba(hz(14), 0.5, 0.12), 0.8), (0.13, kalimba(hz(21), 0.7, 0.2), 1.0)], 0.9), 0.1))    # ré5 puis la5 : ça monte, comme une question
t = temps(0.7); f = hz(4) * 2 ** (-0.6 * np.clip((t - 0.08) / 0.5, 0, 1) / 12); chute = np.sin(2 * np.pi * np.cumsum(f) / SR) * attaque(t, 6) * np.exp(-t / 0.2)
ecrit('oups2', salle(place([(0, kalimba(hz(9), 0.5, 0.13), 0.9), (0.16, chute, 1.0)], 1.0), 0.12))                           # la4 puis mi4 qui s'affaisse : raté, sans dureté
ecrit('coeur2', salle(place([(0, bloop(620, 1240, 0.24), 1.0), (0.09, cloche(hz(28), 0.8, 0.22), 0.5)], 1.0), 0.14))         # bulle + clochette mi6
ecrit('souffle3', souffle(0.6, 450, 2400, 900), crete=0.6)
ecrit('souffle4', souffle(0.7, 1800, 2600, 500), crete=0.6)


def bong(f=494, d=1.0, tau=0.28):
    """Choc doux contre un réverbère : une note de métal creux qui tremble (pas de coup grave)."""
    t = temps(d); vib = 1 + 0.04 * np.sin(2 * np.pi * 7.5 * t) * np.clip(t / 0.12, 0, 1); ph = 2 * np.pi * np.cumsum(f * vib) / SR
    return (np.sin(ph) + 0.3 * np.sin(2.76 * ph) * np.exp(-t / 0.1) + 0.12 * np.sin(5.4 * ph) * np.exp(-t / 0.04)) * attaque(t, 4) * np.exp(-t / tau)


ecrit('bong', salle(place([(0, kalimba(hz(7), 0.3, 0.05), 0.6), (0, bong(), 1.0)], 1.1), 0.12))                              # si4 qui tremble : « boïng » sur le réverbère
