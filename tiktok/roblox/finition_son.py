# Bande-son finale d'un épisode Roblox, prête pour l'assemblage (ASSEMBLAGE_SEUL=1 episode.py) :
#   python3 finition_son.py PLAN.json DOSSIER_VOIX DOSSIER_SORTIE
#   DOSSIER_VOIX   : voix.wav + minutage.json (sortie de tiktok/voix/rythme.py)
#   DOSSIER_SORTIE : voix.wav (la bande-son complète, -15 LUFS, pointe vraie -1 dBFS) + minutage.json + pistes/ + mesure.json
#
# Chaîne (27 déc 2026, après les « bugs de son » de l'ép. 5) :
#   1. pointes de la voix adoucies AVANT le mixage (compresseur lent 2,5:1 puis rattrapage des pointes 6:1), voix ramenée à son niveau moyen
#      d'origine : l'équilibre voix / effets / piano ne bouge pas ;
#   2. mixage par son_episode.py ;
#   3. gain FIXE jusqu'à -15 LUFS + limiteur à anticipation, suréchantillonné 4 fois.
# Ne plus utiliser « loudnorm » en une passe pour monter le niveau : il passe en mode dynamique et écrasait 171 tranches de 10 ms
# de plus de 2 dB (jusqu'à 5 dB, avec des sauts de 3,7 dB en 10 ms) sur les mots forts. Avec cette chaîne : 1 tranche, 2 dB au plus.
import subprocess, json, os, sys, shutil, re
import numpy as np, soundfile as sf

plan, voix_d, D = sys.argv[1:4]
ICI = os.path.dirname(os.path.abspath(__file__)); os.makedirs(D, exist_ok=True); T = os.path.join(D, '_mix'); os.makedirs(T, exist_ok=True)
COMP = ('acompressor=threshold=0.1:ratio=2.5:attack=8:release=150:knee=6:detection=rms:makeup=1,'
        'acompressor=threshold=0.35:ratio=6:attack=0.5:release=40:knee=3:detection=peak:makeup=1')
CIBLE, LIMITE = float(os.environ.get('LUFS', -15)), os.environ.get('LIMITE', '0.89')


def mesure(f):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', f, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1]), float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', r)[-1])


def ff(*a): subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *a], check=True)


i0, p0 = mesure(f'{voix_d}/voix.wav')
ff('-i', f'{voix_d}/voix.wav', '-af', COMP, '-c:a', 'pcm_f32le', f'{T}/_c.wav'); i1, p1 = mesure(f'{T}/_c.wav')
ff('-i', f'{T}/_c.wav', '-af', f'volume={i0 - i1:.2f}dB', '-c:a', 'pcm_s24le', f'{T}/voix.wav'); os.remove(f'{T}/_c.wav')
shutil.copy(f'{voix_d}/minutage.json', f'{T}/minutage.json')
print('voix : %.1f LUFS, pointe %.1f dBFS → %.1f LUFS, pointe %.1f dBFS' % (i0, p0, i0, p1 + i0 - i1))
subprocess.run([sys.executable, os.path.join(ICI, 'son_episode.py'), plan, f'{T}/minutage.json', f'{T}/mix.wav'], env=dict(os.environ, PISTES=f'{D}/pistes'), check=True)
i, p = mesure(f'{T}/mix.wav'); g = CIBLE - i
for essai in range(3):
    ff('-i', f'{T}/mix.wav', '-af', f'volume={g:.2f}dB,aresample=176400,alimiter=level_in=1:level_out=1:limit={LIMITE}:attack=5:release=60:asc=1:level=0:latency=1,aresample=44100',
       '-ar', '44100', '-ac', '2', '-c:a', 'pcm_s16le', f'{D}/voix.wav')
    i2, p2 = mesure(f'{D}/voix.wav')
    if abs(i2 - CIBLE) < 0.08: break
    g += CIBLE - i2
shutil.copy(f'{voix_d}/minutage.json', f'{D}/minutage.json')

# contrôle : de combien le limiteur retient le son, par tranches de 10 ms (gain = projection du final sur le mixage)
a, sr = sf.read(f'{T}/mix.wav', dtype='float32'); b, _ = sf.read(f'{D}/voix.wav', dtype='float32'); W = sr // 100; n = min(len(a), len(b)) // W
P = a[:n * W, 0].reshape(n, W); Q = b[:n * W, 0].reshape(n, W); gdb = 20 * np.log10(np.maximum((P * Q).sum(1) / np.maximum((P * P).sum(1), 1e-9), 1e-6))
act = (P * P).mean(1) > 10 ** -4.5; red = np.median(gdb[act]) - gdb[act]
bilan = {'lufs': i2, 'pointe_vraie_dbfs': p2, 'gain_db': round(g, 2), 'tranches_retenues_plus_de_1_db': int((red > 1).sum()), 'plus_de_2_db': int((red > 2).sum()), 'retenue_max_db': round(float(red.max()), 1)}
json.dump(bilan, open(f'{D}/mesure.json', 'w'), indent=1); print(bilan)
if bilan['plus_de_2_db'] > 10: print('ATTENTION : le limiteur travaille trop (plus de 10 tranches retenues de plus de 2 dB) : baisser LUFS ou revoir les pointes des effets.')
