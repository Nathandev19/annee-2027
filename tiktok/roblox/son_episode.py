# Piste son d'un épisode Roblox : voix + nappe piano + ambiance par lieu + bruitages calés sur les plans.
#   python3 son_episode.py PLAN.json MINUTAGE.json SORTIE.wav
# Niveaux : voix ≈ -23 LUFS ; nappe piano ≈ -36, ambiance cour ≈ -40, bruitages -25 à -30 (mesurer avec ffmpeg ebur128 et ajuster vol).
# Le plan peut contenir "sons": [{"plan": i, "frac": 0.4, "son": "sparkle", "vol": 0.5}, ...] (fichiers dans tiktok/sons/ : nom.wav ou nom.mp3,
# ou tiktok/studio/sons/sfx_nom.mp3). Ambiances automatiques : sfx_cours en boucle sur les plans « cour » et « place », nuit_chambre sur les plans « chambre » de nuit et « grenier »,
# whoosh doux à chaque changement de scène, piano en boucle (fondu à la fin).
import json, sys, os, subprocess
plan_f, minut_f, out = sys.argv[1:4]
ICI = os.path.dirname(os.path.abspath(__file__)); SONS = [os.path.join(ICI, '..', 'sons'), os.path.join(ICI, '..', 'studio', 'sons')]
PL = json.load(open(plan_f)); MI = json.load(open(minut_f)); plans = PL['plans']; duree = MI['duree']
voix = os.path.join(os.path.dirname(minut_f), 'voix_seule.wav')
if not os.path.exists(voix): voix = os.path.join(os.path.dirname(minut_f), 'voix.wav')


def fichier(nom):
    for d in SONS:
        for c in (f'{nom}.wav', f'{nom}.mp3', f'sfx_{nom}.mp3', f'sfx_{nom}.wav'):
            p = os.path.join(d, c)
            if os.path.exists(p): return p
    raise SystemExit(f'son introuvable : {nom}')


# début/fin de chaque plan (même répartition qu'episode.py : poids à l'intérieur de la scène)
bornes = []
for sc_i, sc in enumerate(MI['scenes']):
    mes = [p for p in plans if p['scene'] == sc_i]; tot = sum(p['poids'] for p in mes) or 1; t = sc['a']
    for p in mes:
        d = (sc['b'] - sc['a']) * p['poids'] / tot; bornes.append((p, t, t + d)); t += d
bornes.sort(key=lambda b: b[1])


def intervalles(test):
    out = []
    for p, a, b in bornes:
        if test(p):
            if out and abs(out[-1][1] - a) < 0.05: out[-1][1] = b
            else: out.append([a, b])
    return out


ent = ['-i', voix]; filtres = ['[0]volume=1.0[voix]']; labels = ['[voix]']; n = 1
def ajoute(chemin, filtre, boucle=False):
    global n
    ent.extend((['-stream_loop', '-1'] if boucle else []) + ['-i', chemin]); filtres.append(f'[{n}]{filtre}[a{n}]'); labels.append(f'[a{n}]'); n += 1


# nappe piano
ajoute(fichier('piano'), f'atrim=0:{duree},volume=0.8,afade=t=in:d=1.5,afade=t=out:st={duree - 2.5}:d=2.5', boucle=True)
# ambiance cour (volume par intervalle)
cour = intervalles(lambda p: p['lieu'] in ('cour', 'place'))
if cour:
    expr = '+'.join(f'between(t,{a:.2f},{b:.2f})' for a, b in cour)
    ajoute(fichier('cours'), f"atrim=0:{duree},volume='0.15*({expr})':eval=frame", boucle=True)
# nuit dans la chambre
for a, b in intervalles(lambda p: (p['lieu'].startswith('chambre') and 'nuit' in p['look']) or p['lieu'] == 'grenier'):
    ajoute(fichier('nuit_chambre'), f'atrim=0:{b - a:.2f},afade=t=in:d=0.4,afade=t=out:st={max(0, b - a - 0.6):.2f}:d=0.6,adelay={int(a * 1000)}|{int(a * 1000)},volume=25')  # le son généré est très faible (-70 LUFS)
# whoosh doux à chaque scène
for sc in MI['scenes'][1:]:
    ms = max(0, int((sc['a'] - 0.15) * 1000)); ajoute(fichier('whoosh'), f'adelay={ms}|{ms},volume=0.5')
# bruitages du plan
for ev in PL.get('sons', []):
    p, a, b = bornes[[k for k, (pp, _, _) in enumerate(bornes) if plans.index(pp) == ev['plan']][0]]
    t = a + (b - a) * ev.get('frac', 0.0); ms = int(t * 1000)
    ajoute(fichier(ev['son']), f"adelay={ms}|{ms},volume={ev.get('vol', 0.5)}")
filtres.append(''.join(labels) + f'amix=inputs={len(labels)}:normalize=0:duration=first,alimiter=limit=0.95')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error'] + ent + ['-filter_complex', ';'.join(filtres), '-ar', '44100', '-ac', '2', out], check=True)
print('ok', out, f'{len(labels)} pistes')
