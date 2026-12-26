# Piste son d'un épisode Roblox : voix + nappe piano + ambiance par lieu + bruitages calés sur les plans.
#   python3 son_episode.py PLAN.json MINUTAGE.json SORTIE.wav
# Niveaux : voix ≈ -23 LUFS ; nappe piano ≈ -36, ambiance cour ≈ -40, bruitages -25 à -30 (mesurer avec ffmpeg ebur128 et ajuster vol).
# Le plan peut contenir "sons": [{"plan": i, "frac": 0.4, "son": "sparkle", "vol": 0.5}, ...] (fichiers dans tiktok/sons/ : nom.wav ou nom.mp3,
# ou tiktok/studio/sons/sfx_nom.mp3). Ambiances automatiques : sfx_cours en boucle sur les plans « cour » et « place », nuit_chambre sur les plans « chambre » de nuit et « grenier »,
# whoosh doux à chaque changement de scène, piano en boucle (fondu à la fin).
# Options du plan (v6, bande-son douce) : "ambiances": [{"son", "vol", "looks": [...] et/ou "lieux": [...]}] remplace les ambiances automatiques ;
#   "transitions": [{"scene": i, "son", "vol"}] remplace le whoosh de chaque scène ; "musique": {"son", "vol"} ; un bruitage peut porter "ton" (demi-tons, + = plus aigu).
#   Un bruitage ou une transition peut porter "niveau" à la place de "vol" : niveau momentané visé en LUFS dans le mixage (voix ≈ -23, pointes -20) ; le volume est
#   calculé d'après le son mesuré (règle du 26 déc : -26 à -28 pour un effet, -25 pour un moment fort, -29 à -31 pour une voix d'enfant sous la narration),
#   et "avance" (secondes) : part plus tôt, pour un son dont le sommet arrive après son début (bulle : 0,12).
#   PISTES=dossier : écrit aussi les pistes séparées (voix, musique, ambiances, effets) pour mesurer les niveaux.
import json, sys, os, subprocess, re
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


_mes = {}
def volume(ev, chemin, pre=''):
    """Volume d'un bruitage : "vol" tel quel, ou calculé pour que son niveau momentané maximal (fenêtre de 400 ms, EBU R128) atteigne "niveau"."""
    if 'niveau' not in ev: return ev.get('vol', 0.5)
    cle = (chemin, pre)
    if cle not in _mes:
        r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', chemin, '-af', f'aresample=44100,{pre}apad=pad_dur=0.6,ebur128=metadata=1,ametadata=print:key=lavfi.r128.M:file=-', '-f', 'null', '-'], capture_output=True, text=True)
        _mes[cle] = max(float(x) for x in re.findall(r'lavfi\.r128\.M=(-?[\d.]+)', r.stdout))
    return round(10 ** ((ev['niveau'] - _mes[cle]) / 20), 4)


ent = ['-i', voix]; filtres = ['[0]volume=1.0[voix]']; labels = ['[voix]']; groupes = {'voix': ['[voix]']}; n = 1
def ajoute(chemin, filtre, boucle=False, groupe='effets'):
    global n
    ent.extend((['-stream_loop', '-1'] if boucle else []) + ['-i', chemin]); filtres.append(f'[{n}]{filtre}[a{n}]'); labels.append(f'[a{n}]'); groupes.setdefault(groupe, []).append(f'[a{n}]'); n += 1


# nappe piano
mus = PL.get('musique', {'son': 'piano', 'vol': 0.8})
ajoute(fichier(mus['son']), f"atrim=0:{duree},volume={mus.get('vol', 0.8)},afade=t=in:d=1.5,afade=t=out:st={duree - 2.5}:d=2.5", boucle=True, groupe='musique')
if 'ambiances' in PL:   # ambiances choisies par le plan : une boucle par ambiance, ouverte sur les plans dont le look ou le lieu correspond (fondus de 0,25 s)
    for am in PL['ambiances']:
        iv = intervalles(lambda p: p['look'] in am.get('looks', ()) or p['lieu'] in am.get('lieux', ()))
        if not iv: continue
        expr = '+'.join(f'clip((t-{a - 0.25:.2f})/0.25,0,1)*clip(({b + 0.25:.2f}-t)/0.25,0,1)' for a, b in iv)
        ajoute(fichier(am['son']), f"atrim=0:{duree},volume='{am.get('vol', 0.5)}*min(1,{expr})':eval=frame", boucle=True, groupe='ambiances')
else:
    # ambiance cour (volume par intervalle)
    cour = intervalles(lambda p: p['lieu'] in ('cour', 'place'))
    if cour:
        expr = '+'.join(f'between(t,{a:.2f},{b:.2f})' for a, b in cour)
        ajoute(fichier('cours'), f"atrim=0:{duree},volume='0.15*({expr})':eval=frame", boucle=True, groupe='ambiances')
    # nuit dans la chambre
    for a, b in intervalles(lambda p: (p['lieu'].startswith('chambre') and 'nuit' in p['look']) or p['lieu'] == 'grenier'):
        ajoute(fichier('nuit_chambre'), f'atrim=0:{b - a:.2f},afade=t=in:d=0.4,afade=t=out:st={max(0, b - a - 0.6):.2f}:d=0.6,adelay={int(a * 1000)}|{int(a * 1000)},volume=25', groupe='ambiances')  # le son généré est très faible (-70 LUFS)
if 'transitions' in PL:   # souffles choisis par le plan
    for tr in PL['transitions']:
        ms = max(0, int((MI['scenes'][tr['scene']]['a'] - tr.get('avance', 0.15)) * 1000)); ch = fichier(tr.get('son', 'whoosh')); ajoute(ch, f"adelay={ms}|{ms},volume={volume(tr, ch)}")
else:   # whoosh doux à chaque scène
    for sc in MI['scenes'][1:]:
        ms = max(0, int((sc['a'] - 0.15) * 1000)); ajoute(fichier('whoosh'), f'adelay={ms}|{ms},volume=0.5')
# bruitages du plan
for ev in PL.get('sons', []):
    p, a, b = bornes[[k for k, (pp, _, _) in enumerate(bornes) if plans.index(pp) == ev['plan']][0]]
    t = a + (b - a) * ev.get('frac', 0.0) - ev.get('avance', 0); ms = max(0, int(t * 1000)); ch = fichier(ev['son'])
    ton = f"asetrate={44100 * 2 ** (ev['ton'] / 12):.0f},aresample=44100," if ev.get('ton') else ''   # plus aigu ou plus grave (la durée change avec la hauteur)
    ajoute(ch, f"aresample=44100,{ton}adelay={ms}|{ms},volume={volume(ev, ch, ton)}")
if os.environ.get('PISTES'):   # pistes séparées, mêmes filtres, pour mesurer chaque famille de sons
    os.makedirs(os.environ['PISTES'], exist_ok=True)
    for g, ls in groupes.items():
        fl = filtres + [''.join(ls) + f'amix=inputs={len(ls)}:normalize=0:duration=longest,apad=whole_dur={duree},atrim=0:{duree}[s]'] + [f'{l}anullsink' for l in labels if l not in ls]
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error'] + ent + ['-filter_complex', ';'.join(fl), '-map', '[s]', '-ar', '44100', '-ac', '2', os.path.join(os.environ['PISTES'], g + '.wav')], check=True)
filtres.append(''.join(labels) + f'amix=inputs={len(labels)}:normalize=0:duration=first,alimiter=limit=0.95')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error'] + ent + ['-filter_complex', ';'.join(filtres), '-ar', '44100', '-ac', '2', out], check=True)
print('ok', out, f'{len(labels)} pistes')
