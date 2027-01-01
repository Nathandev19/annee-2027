# python3 decoupe.py json TEXTE.txt SORTIE.json   : texte à lire pour voix_eleven2.py (un paragraphe = une scène)
# python3 decoupe.py plans TEXTE.txt DOSSIER      : remplace les scènes de minutage.json par les plans {repère}
import sys, re, json
mode, src, dst = sys.argv[1:4]
L = [l.strip() for l in open(src) if l.strip()]
if mode == "json":
    json.dump({"scenes": [{"id": str(i), "phrases": [[re.sub(r"\{\w+\}", "", l), None]]} for i, l in enumerate(L)]}, open(dst, "w"), ensure_ascii=False)
else:
    M = json.load(open(f"{dst}/minutage.json")); plans = []; i = 0
    for l in L:
        for cle, t in re.findall(r"\{(\w+)\}([^{]*)", l):
            n = 0
            for k, m in enumerate(t.split()):
                if not (k and m in ":;?!"): n += 1
            mots = M["mots"][i:i + n]; assert mots, cle
            for m in mots: m["s"] = len(plans)
            plans.append({"id": cle, "a": 0 if not plans else round(max(mots[0]["a"] - .12, plans[-1]["fin"] - .05), 3), "fin": mots[-1]["b"]}); i += n
    assert i == len(M["mots"]), (i, len(M["mots"]))
    for p, q in zip(plans, plans[1:] + [{"a": M["duree"]}]): p["b"] = q["a"]; del p["fin"]
    M["scenes"] = plans; json.dump(M, open(f"{dst}/minutage.json", "w"), ensure_ascii=False)
    for p in plans: print(p["id"], p["a"], round(p["b"] - p["a"], 2))
