# Écrit ep8.json (scènes et phrases) à partir du texte : une ligne = une scène, « | » sépare les phrases.
import json, os
T = """Dans cette ville, si on te laisse en vu, tu rétrécis.
Plus on t'ignore, plus tu es petit.
Moi, c'est Lou, dix ans.|Et ce matin, je me suis réveillé dans ma chaussure.
Ici, tout le monde répond tout de suite.
Le prof de maths a écrit à son ex.|Depuis, il fait cours debout sur une gomme.
Ma mamie répond toujours, elle.|Mais avec un seul doigt.|Le temps qu'elle écrive « coucou », papi était déjà perdu dans le canapé.
Et quand on te répond enfin, tu regrandis d'un coup.
Le facteur était dans une boîte aux lettres.|Il y est encore.
Moi, hier soir, j'ai écrit à Zoé : « Tu viens à la fête avec moi ? »|Vu à vingt heures deux.|Et rien.
Huit heures.|Douze centimètres.|À midi, je ferai la taille d'un petit pois.|Alors sa réponse, je vais la chercher à pied.
Neuf heures.|J'ai traversé un pavé.|Un pigeon m'a regardé comme une frite.|J'ai couru.
Dix heures.|Huit centimètres.|Une ombre.|Une chaussure géante.|Tom.|Il s'est penché, et il a souri.|« Oh. Un porte-clés. »
Il m'a accroché à son sac.|Devant toute l'école.|Il m'a même prêté, contre une bille.
Mais le midi, Tom rentre manger chez lui.|Et Tom habite en face de chez Zoé.
Midi moins dix.|Trois centimètres.|J'ai sauté du sac, j'ai couru, je suis passé sous la porte.
J'avais préparé une phrase pour elle.|Une phrase méchante.
Dans sa chambre, il n'y avait personne.|Juste son téléphone, par terre.|Et dessus, quelque chose qui sautait.
C'était Zoé.|Encore plus petite que moi.
Elle sautait sur les lettres, une par une.|Depuis hier soir.|Elle avait écrit : « Ou ».|Il lui manquait le i.
J'ai dit : « Mais qui t'a laissée en vu, toi ? »|Elle a montré l'écran.|Le groupe de la classe.
« Samedi, c'est mon anniversaire. Qui vient ? »|Vu par vingt-six personnes.
Dans les vingt-six, il y avait moi.
J'avais lu.|Je m'étais dit : quelqu'un d'autre va répondre.|On s'était tous dit ça.
Ma phrase méchante, je l'ai avalée.|J'ai sauté sur le i avec elle.|« Oui. »
Et j'ai regrandi d'un coup.
Zoé, elle, tenait sur mon pouce.|Alors j'ai écrit au groupe : « Moi, je viens. Et vous ? »
Vu par trois.|Vu par douze.|Vu par vingt-cinq.|Personne n'a répondu.|Et le plafond s'est éloigné.
Et là, tout en bas de l'écran : « Tom est en train d'écrire… »"""
if __name__ == '__main__':
    S = [{'phrases': [[p, None] for p in l.split('|')]} for l in T.split('\n')]
    json.dump({'titre': 'Brumeville #8 : en vu', 'scenes': S}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ep8.json'), 'w'), ensure_ascii=False, indent=1)
    print(len(S), 'scènes', sum(len(p[0].split()) for s in S for p in s['phrases']), 'mots')
