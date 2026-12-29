# Écrit textes/SIGNE.json : une vidéo « deux personnes dans le même signe », quatre scènes pour chaque mois.
# Une scène « solo » : (phrase, titre à l'écran, humeur, accessoire, mot où l'accessoire arrive, humeur ensuite)
import json, os
ICI = os.path.dirname(os.path.abspath(__file__))
V = {
 "verseau": dict(signe="Verseau", mois=["janvier", "février"], de=["de ", "de "], look=0, coul=[["#2456d6", "#3f6df0"], ["#0f8f93", "#22aeb0"]],
  commun=("Les deux ont l'air détachés. Et les deux mentent.", "Détachés ? Non.", "mentent"),
  a=[("Celui de janvier sort à peine du Capricorne. Lui, il aime sérieusement.", "Il aime sérieusement", "malin", ["liste", ["Fidèle", "Ponctuel", "A un plan"]], "capricorne", "sourire"),
     ("Il ne te dit pas qu'il tient à toi. Il répare ton étagère.", "Sa déclaration", "blase", ["etagere"], "répare", "joie"),
     ("Au premier rendez-vous, il pose des questions comme à un entretien d'embauche.", "Le premier rendez-vous", "sourire", ["bulles", ["Tu te vois où", "dans cinq ans ?"]], "questions", "malin"),
     ("Et s'il te présente ses amis, c'est qu'il y réfléchit depuis trois mois.", "Il te présente ses amis", "sourire", ["gros", "3 mois", "de réflexion"], "trois", "joie")],
  b=[("Celui de février est presque Poissons. Lui, il tombe amoureux en un regard.", "Un seul regard", "sourire", ["coeurs"], "amoureux", "joie"),
     ("Il t'écrit un message de douze lignes à deux heures du matin. Puis il l'efface.", "2 h du matin", "joie", ["message", ["Je voulais te dire", "que depuis mardi", "je pense à toi", "tout le temps et…"], "l'efface"], "message", "triste"),
     ("Il se souvient de ton parfum, mais pas de l'heure du rendez-vous.", "Sa mémoire", "joie", ["liste", ["Ton parfum", "Ton rire", "!L'heure"]], "parfum", "surpris"),
     ("Et quand ça devient sérieux, il lui faut une soirée tout seul. Pas contre toi. Pour mieux revenir.", "Une soirée tout seul", "blase", ["bulles", ["Je reviens", "demain, promis"]], "contre", "sourire")],
  vrai=("Leur vrai point commun ? Quand ils restent, c'est qu'ils l'ont choisi. Personne ne les a retenus.", "Ils restent par choix", "choisi")),
 "scorpion": dict(signe="Scorpion", mois=["octobre", "novembre"], de=["d'", "de "], look=1, coul=[["#8e1f3b", "#b02d4e"], ["#4b2a86", "#653db0"]],
  commun=("Les deux ont déjà regardé ton profil. Jusqu'en 2019.", "Ton profil ? Vu.", "2019"),
  a=[("Celui d'octobre sort à peine de la Balance. Lui, il te séduit avec le sourire.", "Le charme", "malin", ["coeurs"], "séduit", "joie"),
     ("Il te dit « fais comme tu veux ». Ne fais surtout pas comme tu veux.", "Le piège", "sourire", ["bulles", ["Fais comme", "tu veux."]], "«", "blase"),
     ("Quand il est jaloux, il devient très poli. Là, tu as compris.", "Quand il est jaloux", "blase", ["bulles", ["Je t'en prie.", "Passe une bonne", "soirée."]], "poli", "blase"),
     ("Et quand il t'aime, il te garde la dernière part de gâteau. Sans te le dire.", "Sa déclaration", "sourire", ["gateau"], "dernière", "joie")],
  b=[("Celui de novembre est presque Sagittaire. Lui, il annonce la couleur.", "Il annonce la couleur", "joie", ["bulles", ["Bon, on se voit", "quand ?"]], "annonce", "malin"),
     ("Il te dit « tu me plais » au bout de dix minutes. Et il attend ta réponse en te fixant.", "Au bout de 10 minutes", "malin", ["bulles", ["Tu me plais."]], "«", "surpris"),
     ("Quand il boude, ça dure onze minutes. Après, il a faim.", "Quand il boude", "blase", ["gros", "11 min", "chrono en main"], "onze", "joie"),
     ("Et quand il aime, il te défend même quand tu as tort.", "Il te défend", "blase", ["liste", ["De ton côté", "Toujours", "!Objectif"]], "défend", "malin")],
  vrai=("Leur vrai point commun ? Ils te testent un peu, pour savoir si tu restes. Si tu es encore là, c'est gagné.", "Encore là ? Gagné.", "encore")),
 "gemeaux": dict(signe="Gémeaux", mois=["mai", "juin"], de=["de ", "de "], look=2, coul=[["#c77b0a", "#e39a1f"], ["#3c4fb8", "#5468d8"]],
  commun=("Les deux ont commencé à te répondre. Et puis ils ont vu un chien.", "« Il est en train d'écrire »", "chien"),
  a=[("Celui de mai sort à peine du Taureau. Il sait ce qu'il veut, surtout à table.", "Il sait ce qu'il veut", "malin", ["gateau"], "sait", "joie"),
     ("Il te fait rire pendant deux heures, et tu rentres sans savoir si tu lui plais.", "Deux heures de rire", "joie", ["bulles", ["Et là, le mec", "me dit…"]], "rire", "malin"),
     ("Pour te dire qu'il tient à toi, il te donne la moitié de son dessert. La moitié.", "Sa déclaration", "sourire", ["gros", "50 %", "de son dessert"], "donne", "surpris"),
     ("Et quand il s'attache, il range son téléphone. Chez lui, c'est immense.", "Quand il s'attache", "sourire", ["liste", ["Zéro écran", "T'écoute", "Pour de vrai"]], "range", "joie")],
  b=[("Celui de juin est presque Cancer. Lui, il rigole, mais il a tout entendu.", "Il a tout entendu", "joie", ["bulles", ["Haha !", "(noté)"]], "rigole", "blase"),
     ("Il repense à ta phrase de mardi. On est dimanche.", "Ta phrase de mardi", "triste", ["gros", "Dimanche", "et il y pense encore"], "repense", "blase"),
     ("Il te répond « ça va » avec un point à la fin. Ça ne va pas.", "« Ça va. »", "sourire", ["message", ["Ça va."], ""], "«", "triste"),
     ("Et quand il aime, il retient le prénom de ta mère, de ton chat, et de ton ex.", "Quand il aime", "sourire", ["liste", ["Ta mère", "Ton chat", "Ton ex"]], "mère", "malin")],
  vrai=("Leur vrai point commun ? Ils parlent à tout le monde. Mais leurs silences, ils les gardent pour toi.", "Leurs silences, c'est toi", "silences")),
 "cancer": dict(signe="Cancer", mois=["juin", "juillet"], de=["de ", "de "], look=3, coul=[["#3a78b8", "#5695d6"], ["#c4512f", "#e06b45"]],
  commun=("Les deux disent que ça va. Et les deux ont pleuré devant une pub.", "« Ça va, ça va »", "pleuré"),
  a=[("Celui de juin sort à peine des Gémeaux. Lui, il cache ses sentiments derrière une blague.", "Il fait une blague", "joie", ["bulles", ["Je plaisante !", "(non)"]], "cache", "malin"),
     ("Il t'envoie douze vidéos drôles. En vrai, il voulait juste te parler.", "12 vidéos", "sourire", ["gros", "12", "vidéos drôles"], "douze", "triste"),
     ("Quand il est vexé, il dit « non mais c'est bon ». Ce n'est pas bon.", "Quand il est vexé", "sourire", ["bulles", ["Non mais", "c'est bon."]], "«", "blase"),
     ("Et quand il t'aime, il te demande si tu as mangé. Tous les jours.", "Sa déclaration", "sourire", ["message", ["T'as mangé ?", "Et ce midi ?", "Un vrai repas ?"], ""], "mangé", "joie")],
  b=[("Celui de juillet est presque Lion. Lui, il aime en grand, et ça se voit.", "Il aime en grand", "joie", ["coeurs"], "aime", "joie"),
     ("Il prépare ton anniversaire trois mois avant, et il fait semblant d'avoir oublié.", "Ton anniversaire", "malin", ["gateau"], "anniversaire", "surpris"),
     ("Si quelqu'un te parle mal, il se lève avant toi.", "Si on te parle mal", "sourire", ["bulles", ["Pardon ?", "Répète ?"]], "lève", "blase"),
     ("Et quand il aime, tu fais partie de la famille. Sa mère a déjà ton numéro.", "Tu es de la famille", "joie", ["liste", ["Sa mère", "Sa tante", "Le groupe"]], "famille", "joie")],
  vrai=("Leur vrai point commun ? Ils n'oublient rien. Ni les mots qui piquent, ni les mots gentils.", "Ils n'oublient rien", "rien")),
}
# Deux scènes de plus par personne, glissées avant la dernière, pour tenir environ 90 s.
PLUS = {
 "verseau": ([("Quand vous vous disputez, il te sort des arguments. Numérotés.", "En pleine dispute", "blase", ["liste", ["Petit un", "Petit deux", "!Pleurer"]], "arguments", "malin"),
              ("Son point faible, c'est quelqu'un qui rit à ses blagues nulles. Il ne s'en remet jamais.", "Son point faible", "blase", ["bulles", ["C'est l'histoire", "d'un iceberg…"]], "blagues", "joie")],
             [("Quand vous vous disputez, il regarde par la fenêtre. Il est déjà en train de te pardonner.", "En pleine dispute", "triste", ["bulles", ["Bon.", "Tu veux un thé ?"]], "déjà", "sourire"),
              ("Son point faible, c'est une chanson. Si tu lui en envoies une, il l'écoute quarante fois.", "Son point faible", "sourire", ["gros", "40 fois", "la même chanson"], "quarante", "joie")]),
 "scorpion": ([("Quand vous vous disputez, il reste très calme. C'est ça qui est inquiétant.", "En pleine dispute", "sourire", ["bulles", ["Non non,", "je t'écoute."]], "calme", "blase"),
               ("Son point faible, c'est quelqu'un qui le devine. Il fait le mystérieux, mais il adore ça.", "Son point faible", "blase", ["liste", ["Mystérieux", "Secret", "!Discret"]], "mystérieux", "joie")],
              [("Quand vous vous disputez, il dit tout, tout de suite. Et après, il te propose une pizza.", "En pleine dispute", "blase", ["bulles", ["Voilà.", "Pizza ?"]], "après", "joie"),
               ("Son point faible, c'est quelqu'un qui lui dit non. Là, il est très, très intéressé.", "Son point faible", "malin", ["bulles", ["Non ?", "Comment ça, non ?"]], "non", "surpris")]),
 "gemeaux": ([("Quand vous vous disputez, il change de sujet. Et trois sujets plus loin, tu rigoles.", "En pleine dispute", "blase", ["liste", ["La vaisselle", "Les vacances", "Les pingouins"]], "sujet", "joie"),
              ("Son point faible, c'est quelqu'un qui cuisine bien. Là, il répond à tes messages en deux minutes.", "Son point faible", "malin", ["gros", "2 min", "pour te répondre"], "deux", "joie")],
             [("Quand vous vous disputez, il a la réponse parfaite. Mais trois heures après, sous la douche.", "En pleine dispute", "triste", ["bulles", ["Mais oui !", "J'aurais dû", "dire ça !"]], "heures", "surpris"),
              ("Son point faible, c'est quelqu'un qui lui demande si ça va vraiment. Il fond.", "Son point faible", "blase", ["coeurs"], "demande", "joie")]),
 "cancer": ([("Quand vous vous disputez, il fait le ménage. Très fort.", "En pleine dispute", "blase", ["liste", ["L'évier", "Le four", "Le plafond"]], "ménage", "blase"),
             ("Son point faible, c'est quelqu'un qui se souvient d'un détail. Il en parle à tous ses amis.", "Son point faible", "sourire", ["bulles", ["Il s'est souvenu", "de mon thé !"]], "détail", "joie")],
            [("Quand vous vous disputez, il claque la porte. Et il revient, parce qu'il a oublié sa veste.", "En pleine dispute", "blase", ["bulles", ["C'est juste pour", "ma veste."]], "revient", "surpris"),
             ("Son point faible, c'est un compliment. Un seul, et il est de bonne humeur jusqu'à jeudi.", "Son point faible", "blase", ["gros", "1", "compliment"], "compliment", "joie")]),
}
for nom, v in V.items():
    for c, p in zip("ab", PLUS[nom]): v[c][3:3] = p
    s, (m1, m2), (d1, d2) = v["signe"], v["mois"], v["de"]
    solo = lambda qui, i, x: dict(id=f"{'ab'[qui]}{i}", type="solo", qui=qui, titre=x[1], exp=x[2], acc=x[3], mot=x[4], exp2=x[5], phrases=[[x[0], None]])
    sc = [dict(id="accroche", type="accroche", phrases=[[f"{s} {d1}{m1}, ou {s} {d2}{m2} ? En amour, ce n'est pas du tout la même personne.", None]]),
          dict(id="commun", type="commun", titre=v["commun"][1], mot=v["commun"][2], phrases=[[v["commun"][0], None]])]
    sc += [solo(0, i, x) for i, x in enumerate(v["a"])]
    sc += [dict(id="relance", type="relance", phrases=[[f"Si tu en connais un, envoie-lui la vidéo. Maintenant, l'autre.", None]])]
    sc += [solo(1, i, x) for i, x in enumerate(v["b"])]
    sc += [dict(id="vrai", type="vrai", titre=v["vrai"][1], mot=v["vrai"][2], phrases=[[v["vrai"][0], None]]),
           dict(id="offre", type="offre", phrases=[["Et en 2027, ils n'ont pas le même mois de l'amour non plus. Le tien dépend de ta date de naissance. Il est offert, le lien est dans ma bio.", None]]),
           dict(id="question", type="question", phrases=[[f"Alors, {m1} ou {m2} ? Dis-le en commentaire.", None]])]
    json.dump(dict(titre=f"{s} de {m1} ou de {m2}", signe=s, mois=v["mois"], de=v["de"], look=v["look"], coul=v["coul"], scenes=sc), open(f"{ICI}/textes/{nom}.json", "w"), ensure_ascii=False, indent=1)
    print(nom, sum(len(p[0].split()) for x in sc for p in x["phrases"]), "mots")
