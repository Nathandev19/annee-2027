# Série « [Signe], ton partenaire parfait en 2027 n'est PAS celui que tu crois » : python3 partenaire.py DOSSIER
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from signes import S as SIG
ART = {"Vierge": "la", "Balance": "la"}
art = lambda n: ART.get(n, "le") + " " + n
# signe : (croit A, croit B, vrai match, raison, mots du vrai match)
P = {
"Bélier": ("Lion", "Sagittaire", "Balance", "Elle calme ton feu sans l'éteindre. Toi tu fonces, elle te fait respirer avant de tout casser.", ["Équilibre", "Douceur"]),
"Taureau": ("Vierge", "Capricorne", "Scorpion", "Intense, magnétique. Il ne te laisse pas t'endormir dans ta zone de confort.", ["Intensité", "Passion"]),
"Gémeaux": ("Balance", "Verseau", "Sagittaire", "C'est le seul qui suit ton rythme. Et avec lui, tu ne t'ennuies jamais.", ["Aventure", "Liberté"]),
"Cancer": ("Scorpion", "Poissons", "Capricorne", "Il te donne ce que tu cherches depuis toujours : une vraie sécurité. Pas des promesses.", ["Sécurité", "Fidélité"]),
"Lion": ("Bélier", "Sagittaire", "Verseau", "Il ne t'admire pas aveuglément. Il te challenge. Et c'est exactement ce qu'il te faut.", ["Challenge", "Respect"]),
"Vierge": ("Taureau", "Capricorne", "Poissons", "Il t'apprend à lâcher prise. Avec lui, tu arrêtes enfin de tout contrôler.", ["Lâcher prise", "Tendresse"]),
"Balance": ("Gémeaux", "Verseau", "Bélier", "Il décide quand tu hésites. Et il te rend enfin spontanée.", ["Élan", "Spontanéité"]),
"Scorpion": ("Cancer", "Poissons", "Taureau", "Il ne joue jamais avec toi. Avec lui, ta méfiance tombe enfin.", ["Loyauté", "Calme"]),
"Sagittaire": ("Bélier", "Lion", "Gémeaux", "Il te fait rire, il te surprend, et il ne t'enferme jamais.", ["Rire", "Liberté"]),
"Capricorne": ("Taureau", "Vierge", "Cancer", "Il voit le cœur que tu caches derrière ton armure. Et il en prend soin.", ["Douceur", "Foyer"]),
"Verseau": ("Gémeaux", "Balance", "Lion", "Il te réchauffe sans t'étouffer. Et il t'aime pour ce que tu es, bizarreries comprises.", ["Chaleur", "Fierté"]),
"Poissons": ("Cancer", "Scorpion", "Vierge", "Elle te garde les pieds sur terre. Et elle prend soin de toi comme personne.", ["Stabilité", "Attention"]),
}
def script(nom):
    a, b, v, raison, mots = P[nom]; coul = SIG[nom][1]; mois = SIG[nom][6].lower()
    ph = lambda x: [x, None]
    sc = [
     {"type": "intro", "signe": nom, "couleur": coul, "phrases": [ph(f"Attends… t'es {nom} ? Ton partenaire parfait en 2027… c'est pas celui que tu crois.")]},
     {"type": "saison", "role": "faux", "signe": nom, "ca": a, "cb": b, "couleur": coul, "mots": [a, b, "Trop pareil"],
      "phrases": [ph(f"Tout le monde te dit : {art(a)} ou {art(b)}. Même énergie que toi."), ph("Sauf que deux comme toi… ça s'épuise vite.")]},
     {"type": "cle", "role": "vrai", "signe": nom, "v": v, "couleur": SIG[v][1], "mots": [v] + mots,
      "phrases": [ph(f"Ton vrai match, c'est {art(v)}."), ph(raison), ph("Et le pire ? Tu l'as sûrement déjà croisé sans le voir."), ph(f"Et en 2027, ouvre l'œil en {mois}.")]},
     {"type": "outro", "signe": nom, "couleur": coul, "phrases": [ph("Ton mois de l'amour à toi dépend de ta date de naissance. Il est offert, en lien dans la bio."), ph("Et dis-moi en commentaire si c'est vrai.")]},
    ]
    return {"titre": f"{nom}, ton partenaire parfait en 2027", "scenes": sc}
if __name__ == "__main__":
    os.makedirs(sys.argv[1], exist_ok=True)
    for n in P: json.dump(script(n), open(f"{sys.argv[1]}/{n}.json", "w"), ensure_ascii=False, indent=1)
