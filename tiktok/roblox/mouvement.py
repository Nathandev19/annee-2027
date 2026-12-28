# Mesure du mouvement de caméra plan par plan (zoom, déplacement) et du mouvement des sujets
# usage : python3 mouvement.py VIDEO PLANS.json  -> VIDEO_mouvement.json + résumé
import cv2, sys, json, os, numpy as np
vid, pj = sys.argv[1], sys.argv[2]
plans = json.load(open(pj))['plans']
cap = cv2.VideoCapture(vid); fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
W, H = 180, 320
masque = np.full((H, W), 255, np.uint8); masque[int(H * 0.50):int(H * 0.74), :] = 0   # bande des sous-titres
pas = max(1, round(fps / 10))
def image(i):
    cap.set(cv2.CAP_PROP_POS_FRAMES, i); ok, im = cap.read()
    return cv2.cvtColor(cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY) if ok else None
res = []
for n, (t0, t1) in enumerate(plans):
    i0, i1 = int(round((t0 + 0.12) * fps)), int(round((t1 - 0.12) * fps))
    if i1 - i0 < pas: res.append(None); continue
    prev = image(i0); zoom = 0.0; dx = dy = 0.0; rest = []; k = 0
    for i in range(i0 + pas, i1 + 1, pas):
        cur = image(i)
        if cur is None or prev is None: break
        pts = cv2.goodFeaturesToTrack(prev, 300, 0.01, 5, mask=masque)
        if pts is not None and len(pts) >= 12:
            nxt, st, _ = cv2.calcOpticalFlowPyrLK(prev, cur, pts, None, winSize=(21, 21), maxLevel=3)
            a, b = pts[st[:, 0] == 1].reshape(-1, 2), nxt[st[:, 0] == 1].reshape(-1, 2)
            if len(a) >= 12:
                M, inl = cv2.estimateAffinePartial2D(a, b, method=cv2.RANSAC, ransacReprojThreshold=1.5)
                if M is not None:
                    s = float(np.hypot(M[0, 0], M[1, 0])); zoom += np.log(s)
                    # déplacement du centre de l'image
                    c = M @ np.array([W / 2, H / 2, 1.0]); dx += (c[0] - W / 2) / W; dy += (c[1] - H / 2) / H
                    # mouvement propre des sujets : points qui ne suivent pas la caméra
                    pred = (M[:, :2] @ a.T).T + M[:, 2]; ecart = np.hypot(*(b - pred).T)
                    rest.append(float(np.mean(ecart > 1.5)))
        prev = cur; k += 1
    d = max(0.2, (i1 - i0) / fps)
    res.append({"plan": n, "duree": round(t1 - t0, 2), "zoom": round(float(np.exp(zoom)), 3), "dx": round(dx, 3), "dy": round(dy, 3),
                "zoom_s": round(abs(zoom) / d, 4), "depl_s": round(float(np.hypot(dx, dy)) / d, 4), "sujets": round(float(np.mean(rest)) if rest else 0.0, 3)})
r = [x for x in res if x]
def cl(x):
    if x['zoom_s'] >= 0.02 and x['zoom'] > 1: return 'avance'
    if x['zoom_s'] >= 0.02: return 'recule'
    if x['depl_s'] >= 0.03: return 'glisse'
    return 'fixe'
for x in r: x['type'] = cl(x)
n = len(r); part = lambda t: round(sum(1 for x in r if x['type'] == t) / n, 2)
stats = {"video": os.path.basename(vid), "plans_mesures": n, "avance": part('avance'), "recule": part('recule'), "glisse": part('glisse'), "fixe": part('fixe'),
         "zoom_median_par_plan": round(float(np.median([max(x['zoom'], 1 / x['zoom']) for x in r])), 3),
         "depl_median_par_plan": round(float(np.median([np.hypot(x['dx'], x['dy']) for x in r])), 3),
         "sujets_median": round(float(np.median([x['sujets'] for x in r])), 3),
         "plans_sujets_actifs": round(sum(1 for x in r if x['sujets'] > 0.25) / n, 2)}
json.dump({"stats": stats, "plans": r}, open(os.path.splitext(vid)[0] + '_mouvement.json', 'w'))
print(json.dumps(stats))
