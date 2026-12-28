# Resserre une voix off (débit × FACTEUR, hauteur gardée) et ajoute des respirations au début de certaines scènes.
# python3 rythme.py DOSSIER_ENTREE DOSSIER_SORTIE FACTEUR "scene:pause,scene:pause"
#   DOSSIER_ENTREE contient voix.wav + minutage.json (voix_eleven2.py) ; la sortie a voix.wav + minutage.json recalés.
#   Dépendances : pip install praat-parselmouth soundfile scipy numpy.
#
# Trois règles, apprises sur l'ép. 5 de Brumeville (27 déc 2026, « bugs de son sur certains mots ») :
#   1. Accélération par PSOLA (Praat, fait pour la parole) et non par atempo de ffmpeg : atempo abîmait 35 débuts de mots
#      (attaque avalée ou doublée, jusqu'à 23 dB d'écart sur 10 ms) ; PSOLA en laisse 3, à moins de 8 dB.
#   2. Les repères de mots d'ElevenLabs sont EN RETARD sur le son, de 20 à 280 ms. Une respiration insérée au repère tombe donc
#      dans le mot suivant : un bout de syllabe reste avant le silence (« Ro… se »). On coupe dans le VRAI silence le plus proche,
#      mesuré sur le son, avec un fondu de 5 ms de chaque côté. Les mots gardent exactement le même calage qu'avant.
#   3. Le mp3 commence d'un coup, avec un décalage continu : passe-haut à 45 Hz et entrée en 15 ms, sinon petit « tic » au tout début.
# Praat place au hasard les sons non voisés : deux passages donnent deux fichiers un peu différents. Vérifier le fichier qu'on garde.
import json, sys, os
import numpy as np, soundfile as sf, parselmouth
from scipy.signal import butter, sosfiltfilt

src, out, k = sys.argv[1], sys.argv[2], float(sys.argv[3])
pauses = {int(a): float(b) for a, b in (x.split(':') for x in sys.argv[4].split(','))} if len(sys.argv) > 4 and sys.argv[4] else {}
os.makedirs(out, exist_ok=True)
m = json.load(open(f'{src}/minutage.json')); sc = m['scenes']; n = len(sc)
x, sr = sf.read(f'{src}/voix.wav', dtype='float32')
if x.ndim > 1: x = x.mean(1)
x = sosfiltfilt(butter(2, 45, 'highpass', fs=sr, output='sos'), x.astype('float64')).astype('float32')
d0 = int(np.argmax(np.abs(x) > 1e-4)); nf = int(0.015 * sr); x[:d0] = 0; x[d0:d0 + nf] *= np.linspace(0, 1, nf, dtype='float32') ** 2
N = int(round(len(x) / k))
y = parselmouth.Sound(x.astype('float64'), sampling_frequency=sr).lengthen(minimum_pitch=75, maximum_pitch=500, factor=1 / k).values[0].astype('float32')
y = y[:N] if len(y) >= N else np.concatenate([y, np.zeros(N - len(y), 'float32')])
t = lambda v: v / k

# niveau par tranches de 2,5 ms, lissé : sert à trouver les vrais silences
H = int(sr * 0.0025)
env = 20 * np.log10(np.maximum(np.sqrt((y[:len(y) // H * H].reshape(-1, H) ** 2).mean(1)), 1e-7)); env = np.convolve(env, np.ones(3) / 3, 'same')


def vraie_coupe(c):
    """Échantillon où couper près du repère c (secondes) : dans le silence d'au moins 40 ms le plus proche, cherché de 500 ms avant à 60 ms après."""
    a, b = max(0, int((c - 0.50) * sr / H)), min(len(env), int((c + 0.06) * sr / H)); calme = env[a:b] < -52
    plages, j = [], 0
    while j < len(calme):
        if calme[j]:
            q = j
            while q < len(calme) and calme[q]: q += 1
            if (q - j) * H / sr >= 0.04: plages.append((a + j, a + q))
            j = q
        else: j += 1
    if plages:
        pa, pb = min(plages, key=lambda p: abs(c * sr / H - p[1]))
        return int((pb * H / sr - min(0.03, (pb - pa) * H / sr / 2)) * sr), 'silence de %d ms' % ((pb - pa) * H / sr * 1000)
    jmin = a + int(np.argmin(env[a:b]))
    return jmin * H + H // 2, 'PAS DE VRAI SILENCE : creux à %.0f dB, à écouter' % env[jmin]


F = int(0.005 * sr)
def fondu(seg, debut, fin):
    seg = seg.copy()
    if debut and len(seg) > F: seg[:F] *= np.linspace(0, 1, F, dtype='float32')
    if fin and len(seg) > F: seg[-F:] *= np.linspace(1, 0, F, dtype='float32')
    return seg


morceaux, pos, premier = [], 0, True
for i in range(1, n):
    p = pauses.get(i, 0.0)
    if p <= 0: continue
    c = t(sc[i]['a'])                                     # repère d'ElevenLabs : milieu entre le dernier mot de la scène i-1 et le premier de la scène i
    cut, nature = vraie_coupe(c)
    print(f"scène {i} : respiration de {p:.2f} s, coupe avancée de {(c - cut / sr) * 1000:+.0f} ms ({nature})")
    morceaux.append(fondu(y[pos:cut], not premier, True)); morceaux.append(np.zeros(int(round(p * sr)), 'float32')); pos = cut; premier = False
morceaux.append(fondu(y[pos:], not premier, False))
v = np.concatenate(morceaux)

# minutage : même règle qu'avant (les mots d'une scène sont décalés de la somme des respirations qui la précèdent)
dec, cum = [], 0.0
for i in range(n):
    cum += pauses.get(i, 0.0); dec.append(cum)
for i, s in enumerate(sc):
    s['a'] = round(t(s['a']) + (dec[i - 1] if i else 0.0), 3); s['b'] = round(t(s['b']) + dec[i], 3)
for w in m['mots']:
    w['a'] = round(t(w['a']) + dec[w['s']], 3); w['b'] = round(t(w['b']) + dec[w['s']], 3)
m['duree'] = round(t(m['duree']) + cum, 2); sc[-1]['b'] = m['duree']
cible = int(round(m['duree'] * sr)); v = v[:cible] if len(v) >= cible else np.concatenate([v, np.zeros(cible - len(v), 'float32')])
sf.write(f'{out}/voix.wav', v, sr, subtype='PCM_24')

# sous-titres : le premier mot d'une phrase qui suit un vrai silence est recalé sur le début réel du son (le repère est en retard)
H2 = int(sr * 0.005); e2 = 20 * np.log10(np.maximum(np.sqrt((v[:len(v) // H2 * H2].reshape(-1, H2) ** 2).mean(1)), 1e-7)); calme = e2 < -50
debuts = [i * H2 / sr for i in range(14, len(e2) - 12) if calme[i - 14:i].all() and e2[i] >= -50 and e2[i:i + 12].max() > -35]
mots, recales = m['mots'], 0
for q, w in enumerate(mots):
    if q and mots[q - 1]['mot'][-1] not in '.?!…': continue
    pr = [d for d in debuts if -0.40 <= d - w['a'] <= 0.15]
    if not pr: continue
    d = min(pr, key=lambda z: abs(z - w['a']))
    if w['a'] - d > 0.05:
        w['a'] = round(max(d - 0.015, sc[w['s']]['a'], mots[q - 1]['a'] + 0.05 if q else 0), 3); recales += 1
json.dump(m, open(f'{out}/minutage.json', 'w'), ensure_ascii=False)
print('durée', m['duree'], 'audio', round(len(v) / sr, 2), 'mots/min', round(len(mots) / m['duree'] * 60), '; débuts de phrase recalés :', recales)
