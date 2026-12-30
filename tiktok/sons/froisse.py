"""Frôlement doux (tissu, pinceau, cartable) tiré de papier.mp3 : même texture, sans les craquements secs.
   python3 froisse.py papier.mp3 froisse.wav
Le son d'origine a 29 dB de facteur de crête et 14 impulsions sèches : sous la voix, on croit entendre le son qui grésille
(retour de Nathan sur l'ép. 5, 27 déc 2026). NE PLUS UTILISER papier.mp3 dans un épisode : prendre froisse.wav."""
import numpy as np, soundfile as sf, subprocess, sys
from scipy.signal import butter, sosfiltfilt
src, out = sys.argv[1:3]; sr = 44100
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', src, '-ac', '1', '-ar', str(sr), '/tmp/_p.wav'], check=True)
x = sf.read('/tmp/_p.wav', dtype='float32')[0].astype('float64')
x = sosfiltfilt(butter(4, [350, 3800], 'bandpass', fs=sr, output='sos'), x)
def rms_glissant(s, ms):
    n = int(sr * ms / 1000) | 1; return np.sqrt(np.convolve(s ** 2, np.ones(n) / n, 'same') + 1e-12)
rapide = rms_glissant(x, 1.5)
y = x / np.maximum(rapide, 1e-5)                     # texture seule : chaque millième de seconde au même niveau, donc plus aucune pointe isolée
y = sosfiltfilt(butter(2, 3200, 'lowpass', fs=sr, output='sos'), y)
D = 0.75; y = y[int(0.05 * sr):int(0.05 * sr) + int(D * sr)]; n = len(y); t = np.arange(n) / sr
# enveloppe dessinée : monte en 60 ms, tient jusqu'à 0,30 s, s'éteint en douceur à 0,75 s (rien ne traîne dans un silence qui suit)
env = np.clip(t / 0.06, 0, 1) ** 2 * np.where(t < 0.30, 1.0, 0.5 * (1 + np.cos(np.pi * np.clip((t - 0.30) / (D - 0.30), 0, 1))))
y = y * env; y = y / np.abs(y).max() * 0.5
sf.write(out, y.astype('float32'), sr, subtype='PCM_16')
pk = np.abs(y).max(); r = np.sqrt((y ** 2).mean()); H = 44; m = n // H; e = np.sqrt((y[:m * H].reshape(m, H) ** 2).mean(1)); loc = np.convolve(e, np.ones(41) / 41, 'same')
print('durée %.2f s, crête %.1f dB, impulsions sèches %d' % (n / sr, 20 * np.log10(pk / r), ((e > 4 * loc) & (e > 0.05 * pk)).sum()))
