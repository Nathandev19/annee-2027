# Superviseur du rendu final : trois files (rue, intérieurs, renfort) qui se partagent les images par verrous ; arrête le plus gros au-dessus de la limite mémoire et relance.
#   python3 garde.py LIMITE_MO N_PROCESSUS [DOSSIER]     (DOSSIER contient final_plan.json et voix/minutage.json)
import subprocess, time, glob, os, sys, json
D = sys.argv[3] if len(sys.argv) > 3 else '/home/user/ext/ep6'; F = D + '/final'; os.makedirs(F + '/img', exist_ok=True)
LIM, NP = int(sys.argv[1]), int(sys.argv[2]); EP = '/home/user/annee-2027/tiktok/roblox/episode.py'
M = json.load(open(D + '/final_plan.json'))['plans']; INT = ','.join(sorted({p['lieu'] for p in M} - {'place'})); MI = json.load(open(D + '/voix/minutage.json'))
N = int(MI['duree'] * 30); lieu = []
b = []
for i, sc in enumerate(MI['scenes']):
    mes = [p for p in M if p['scene'] == i]; tot = sum(p['poids'] for p in mes); t = sc['a']
    for p in mes: d = (sc['b'] - sc['a']) * p['poids'] / tot; b.append((t, t + d, p['lieu'])); t += d
for i in range(N): lieu.append(next((l for x, y, l in b if x <= i / 30 < y), b[-1][2]))
def dit(*a):
    with open(F + '/garde.log', 'a') as g: print(time.strftime('%H:%M:%S'), *a, file=g, flush=True)
def reste():
    n = {'place': 0, 'int': 0}
    for i in range(N):
        if not os.path.exists(f'{F}/img/f{i:05d}.png') and not os.path.exists(f'{F}/img/f{i:05d}.png.verrou'): n['place' if lieu[i] == 'place' else 'int'] += 1
    return n
def rss(p):
    try: return int(next(l for l in open(f'/proc/{p}/status') if l.startswith('VmRSS')).split()[1]) // 1024
    except Exception: return 0
P = []; k = 0
def lance(genre):
    global k; k += 1
    e = dict(os.environ, NO_RT='1', VERROUS='1', SANS_ASSEMBLAGE='1', SEUL_LIEU='place' if genre == 'place' else INT)
    p = subprocess.Popen(['python3', EP, 'final_plan.json', 'voix/minutage.json', 'final', '720', '1280', '10'], cwd=D, env=e, stdout=open(f'{F}/p{k}.log', 'w'), stderr=subprocess.STDOUT); P.append([p, genre, time.time()]); dit('lance', genre, p.pid)
while True:
    for q in P[:]:
        if q[0].poll() is not None: dit('fini', q[1], q[0].pid, 'code', q[0].returncode); P.remove(q)
    R = reste(); tot = sum(rss(q[0].pid) for q in P)
    if tot > LIM and P: q = max(P, key=lambda q: rss(q[0].pid)); dit('mémoire', tot, 'arrêt', q[0].pid); q[0].terminate(); q[0].wait(); P.remove(q); continue
    if not P and not (R['place'] or R['int']):
        orph = [f'{F}/img/f{i:05d}.png' for i in range(N) if not os.path.exists(f'{F}/img/f{i:05d}.png')]   # réservées par un processus arrêté
        if not orph: dit('terminé'); break
        for f in orph: os.path.exists(f + '.verrou') and os.remove(f + '.verrou')
        dit('verrous orphelins libérés', len(orph)); continue
    if len(P) < NP and (not P or time.time() - P[-1][2] > 100):
        n = {g: sum(1 for q in P if q[1] == g) for g in ('place', 'int')}
        # les longs d'abord : un processus « rue » de plus que d'« intérieurs » au départ
        g = max(('place', 'int'), key=lambda g: R[g] * (1.6 if g == 'place' else 1) / (n[g] + 1) if R[g] > 15 * n[g] else -1)
        if R[g] > (25 * n[g] if P else 0): lance(g)
    time.sleep(6)
