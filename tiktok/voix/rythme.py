# Resserre une voix off (débit × FACTEUR, hauteur gardée) et ajoute des respirations au début de certaines scènes.
# python3 rythme.py DOSSIER_ENTREE DOSSIER_SORTIE FACTEUR "scene:pause,scene:pause"
#   DOSSIER_ENTREE contient brut.mp3 + minutage.json (voix_eleven2.py) ; la sortie a voix.wav + minutage.json recalés.
#   Les coupes se font à la frontière des scènes (milieu du silence entre deux mots), jamais dans un mot.
import json, sys, os, subprocess
src, out, k = sys.argv[1], sys.argv[2], float(sys.argv[3])
pauses = {int(a): float(b) for a, b in (x.split(':') for x in sys.argv[4].split(','))} if len(sys.argv) > 4 and sys.argv[4] else {}
os.makedirs(out, exist_ok=True)
m = json.load(open(f'{src}/minutage.json')); sc = m['scenes']; n = len(sc)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{src}/voix.wav', '-af', f'atempo={k}', '-ar', '44100', f'{out}/_vite.wav'], check=True)
t = lambda x: x / k
# morceaux : une scène = un morceau [a, b] de la voix resserrée ; silence inséré avant les scènes demandées
dec, cum, filtres, entrees = [], 0.0, [], []
for i, s in enumerate(sc):
    cum += pauses.get(i, 0.0); dec.append(cum)
    a, b = t(s['a']), t(s['b'])
    filtres.append(f"[0:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,adelay={int(pauses.get(i, 0.0) * 1000)}:all=1[p{i}]"); entrees.append(f'[p{i}]')
fc = ';'.join(filtres) + ';' + ''.join(entrees) + f'concat=n={n}:v=0:a=1[s]'
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{out}/_vite.wav', '-filter_complex', fc, '-map', '[s]', '-ar', '44100', f'{out}/voix.wav'], check=True)
os.remove(f'{out}/_vite.wav')
for i, s in enumerate(sc):
    s['a'] = round(t(s['a']) + (dec[i - 1] if i else 0.0), 3); s['b'] = round(t(s['b']) + dec[i], 3)
for w in m['mots']:
    w['a'] = round(t(w['a']) + dec[w['s']], 3); w['b'] = round(t(w['b']) + dec[w['s']], 3)
m['duree'] = round(t(m['duree']) + cum, 2); sc[-1]['b'] = m['duree']
json.dump(m, open(f'{out}/minutage.json', 'w'), ensure_ascii=False)
d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'{out}/voix.wav'], capture_output=True, text=True).stdout)
print('durée', m['duree'], 'audio', round(d, 2), 'mots/min', round(len(m['mots']) / m['duree'] * 60))
