# Musique et bruitages calés sur les mots : SIGNE=lion python3 sons.py DOSSIER (minutage.json + voix.wav) -> son.wav
# Sans SIGNE : la vidéo du Taureau.
import json, sys, os, subprocess
ICI = os.path.dirname(os.path.abspath(__file__)); W = sys.argv[1]; S = os.path.join(ICI, "..", "sons")
M = json.load(open(f"{W}/minutage.json")); Q = {s["id"]: s for s in M["scenes"]}; I = {s["id"]: i for i, s in enumerate(M["scenes"])}
T = lambda sc, mot: next(m["a"] for m in M["mots"] if m["s"] == I[sc] and mot in m["mot"].lower())
SIGNE = os.environ.get("SIGNE", "taureau")
# Passage dépouillé (début, fin) : la trahison, sans musique ni bruitage. « cache » ramène la musique.
VIDE = {"taureau": ("decoit", "chaise"), "lion": ("blesse", "porte"), "vierge": ("blesse", "range"), "scorpion": ("blesse", "numero"),
        "cancer": ("blesse", "gateau"), "balance": ("blesse", "part"), "gemeaux": ("blesse", "fini"), "poissons": ("blesse", "nage"), "belier": ("blesse", "plus"), "sagittaire": ("blesse", "dos")}[SIGNE]
RETOUR = "garde" if SIGNE == "taureau" else "cache"
# Passages discrets : un plan sur trois, celui qui s'ouvre en rond, et jamais pendant la chaise vide.
ev = [(s["a"] - .06, "swoosh_in" if i % 2 else "whoosh", .13) for i, s in enumerate(M["scenes"]) if i and i % 3 == 0 and not I[VIDE[0]] <= i <= I[VIDE[1]]]
def P(son, v, *l): ev.extend((T(*x.split(":")) - .07, son, v) for x in l)
if SIGNE == "taureau":
    P("sparkle", .32, "ouv:tu", "quartz:quartz", "jupiter:chance", "arbre:2027", "pleine:pleine", "parole:tiens", "cherche:cherches", "stars:partages", "fin:envoie")
    P("pop", .36, "dates:20", "dates:mai", "vert:vert", "canape:prendre", "annees:2000", "annees:2012", "annees:2024", "trio:rencontre", "trio:toit", "trio:travail", "frite:pioche", "plan:change", "arrive:arrive", "colle:vierge", "colle:capricorne", "colle:cancer", "colle:poissons", "lion:dernier", "gateau:pâtissier", "adele:adele", "cruz:penélope", "rock:rock", "boite:messages", "boite:tickets", "boite:photos", "pasmoi:pas")
    P("chime", .26, "venus:vénus", "six:six", "repousse:repousse", "lune:14", "garde:gardes", "oppose:scorpion")
else:
    fin = lambda sc: M["mots"][max(k for k, m in enumerate(M["mots"]) if m["s"] == I[sc])]["a"] - .07
    def F(son, v, ids): ev.extend((fin(x), son, v) for x in ids.split() if x in I)
    # Communs à tous les signes : tintement sur chaque fiche d'identité, pop sur les listes.
    P("sparkle", .32, "jupiter:chance", "pleine:pleine") if "pleine" in I else P("sparkle", .32, "jupiter:chance", "deux:avril" if "deux" in I else "nouvelle:nouvelle")
    F("sparkle", .32, "stars fin"); ev.append((T("ouv", "tombe") - .07, "sparkle", .28))  # jamais sur « Tu es » : il couvrait les premiers mots
    F("chime", .26, "soleil mercure pluton dimanche mercredi mardi oeil saphir grenat un cinq huit astre lundi pierre chiffre venus vendredi opale sept citrine trois3 oppose neptune jeudi amethyste mars jaspe planete turquoise"); F("pop", .36, "star1 star2 star3")
    ev.extend((m["a"] - .07, "pop", .36) for m in M["mots"] if (m["s"] in (I["dates"], I["annees"]) and m["mot"][0].isdigit()) or (m["s"] == I["colle"] and m["mot"][0].isupper() and m["mot"].lower() != "en"))
    F("pop", .36, {"lion": "feu or fleur bijou juillet blague merci vu acteur chef coiffeur prof vrai defend",
                   "vierge": "terre heure marine fleur retour laisse vaisselle retard pharma archi couture libraire cherche compliment",
                   "scorpion": "eau bordeaux fleur ouvre prochain prepare rien demi epaule enquete psy plongeur chirurgien vrai teste",
                   "cancer": "eau argent fleur garde mange colle cuisinier photographe croit vrai",
                   "balance": "air rose fleur epines choisis veux resto amis avocat styliste archi mariage vrai dit voiture",
                   "gemeaux": "messages air sujet jaune avis fleur cloches finis attends ok ascenseur journaliste vendeur interprete radio vrai une",
                   "poissons": "eau perdu lagon ailleurs fleur sent date non grave cris sensible mieux musicien infirmier veto illustrateur vrai ment",
                   "belier": "feu lundi rouge feurouge compte fleur finis pardon onyva file lent tres pompier sportif patron urgentiste vrai avance",
                   "sagittaire": "feu sac violet train billets fleur vase rester promesse rien planning pizza arrive guide prof pilote reporter vrai attend"}[SIGNE])
M.update(tempo=104, vide=[Q[VIDE[0]]["a"], Q[VIDE[1]]["b"] - .3], haut=Q[RETOUR]["a"] - .2); json.dump(M, open(f"{W}/musique.json", "w"))
subprocess.run([sys.executable, os.path.join(ICI, "../signe/musique.py"), f"{W}/musique.json", f"{W}/fond.wav"], check=True)
e, f = ["-i", f"{W}/voix.wav"], ""
for i, (t, son, v) in enumerate(ev): e += ["-i", f"{S}/{son}.wav"]; ms = max(0, int(t * 1000)); f += f"[{i+1}]adelay={ms}|{ms},volume={v}[e{i}];"
n = len(ev) + 1; e += ["-i", f"{W}/fond.wav"]
f += f"[0]acompressor=threshold=0.1:ratio=3:attack=8:release=120:knee=6,asplit=2[v][cle];[{n}]volume=0.13,afade=t=in:d=1.4[mu];[mu][cle]sidechaincompress=threshold=0.03:ratio=2.5:attack=30:release=350[fond];"
f += "[v][fond]" + "".join(f"[e{i}]" for i in range(len(ev))) + f"amix=inputs={len(ev)+2}:normalize=0:duration=first"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *e, "-filter_complex", f, "-ar", "44100", "-c:a", "pcm_f32le", f"{W}/mixage.wav"], check=True)
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", f"{W}/mixage.wav", "-af", "loudnorm=print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
gain = -15 - float(json.loads(r[r.rindex("{"):r.rindex("}") + 1])["input_i"])
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{W}/mixage.wav", "-af", f"volume={gain:.2f}dB,aresample=176400,alimiter=limit=0.87:level=false:attack=5:release=60:latency=1,aresample=44100", "-ar", "44100", "-c:a", "pcm_s16le", f"{W}/son.wav"], check=True)
print("bruitages", len(ev), "gain", round(gain, 2), "dB")
