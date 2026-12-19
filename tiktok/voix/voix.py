# Génère la voix off (piper, voix fr siwis) et le minutage des mots : python3 voix.py PIPER MODELE SORTIE
import json, subprocess, sys, wave, os
piper, modele, out = sys.argv[1:4]
SCRIPT = sys.argv[4] if len(sys.argv) > 4 else os.path.join(os.path.dirname(__file__) or '.', 'script.json')
os.makedirs(out, exist_ok=True)
S = json.load(open(SCRIPT))
PAUSE, FIN_SCENE, t, wavs, minutage = 0.28, 0.45, 0.6, [], []
for si, sc in enumerate(S['scenes']):
    debut = t
    for pi, (aff, dit) in enumerate(sc['phrases']):
        f = f'{out}/s{si}_{pi}.wav'
        subprocess.run([piper, '-m', modele, '-f', f, '--length_scale', '0.92'], input=(dit or aff).encode(), check=True, capture_output=True)
        with wave.open(f) as w: d = w.getnframes() / w.getframerate()
        mots = []
        for m in aff.split():
            if mots and m in ':;?!': mots[-1] += '\u00a0' + m
            else: mots.append(m)
        poids = [len(m) + 2 for m in mots]; tot = sum(poids); x = t
        for m, p in zip(mots, poids):
            minutage.append({'s': si, 'p': pi, 'mot': m, 'a': round(x, 3), 'b': round(x + d * p / tot, 3)}); x += d * p / tot
        wavs.append((f, t)); t += d + PAUSE
    sc['a'], sc['b'] = debut - (0.6 if si == 0 else 0), t + FIN_SCENE
    t += FIN_SCENE
duree = round(t + 0.8, 2)
json.dump({'duree': duree, 'scenes': [{k: v for k, v in sc.items()} for sc in S['scenes']], 'mots': minutage}, open(f'{out}/minutage.json', 'w'), ensure_ascii=False)
# Piste audio : chaque phrase posée à son instant.
filtres = ''.join(f'[{i}]adelay={int(a*1000)}|{int(a*1000)}[d{i}];' for i, (_, a) in enumerate(wavs))
cmd = ['ffmpeg', '-y', '-loglevel', 'error'] + sum([['-i', f] for f, _ in wavs], []) + ['-filter_complex', filtres + ''.join(f'[d{i}]' for i in range(len(wavs))) + f'amix=inputs={len(wavs)}:normalize=0,apad=whole_dur={duree}', '-ar', '44100', f'{out}/voix.wav']
subprocess.run(cmd, check=True)
print('durée', duree)
