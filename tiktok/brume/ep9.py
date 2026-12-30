# Écrit ep9.json (scènes et phrases) à partir du texte : une ligne = une scène, « | » sépare les phrases.
import json, os
T = """Dans cette ville, le premier janvier, ta vraie résolution se colle sur ton front.
Tout le monde peut la lire.|Sauf toi.
Moi, c'est Lou, dix ans.|Et ce matin, maman a lu la mienne.|Elle a lâché son bol.
Le maire avait promis de travailler plus.|Sur son front : « Faire la sieste sans me faire prendre. »
Le prof de sport : « Arrêter de courir. »
Et si tu ne la tiens pas avant minuit, tu la gardes.|Mon voisin a la même depuis onze ans : « Rendre la perceuse. »
Moi, je ne sais pas ce que j'ai.|Dans le miroir, c'est blanc.|Et personne ne te le dira.|Celui qui te la lit, il l'attrape.
Huit heures.|Le facteur me lit.|Il me serre la main.|Longtemps.|« Courage, petit. »
Neuf heures.|La boulangère me lit.|Elle m'offre un croissant.|Elle n'a jamais rien offert à personne.
Dix heures.|Trois papis sur un banc.|Ils lisent.|Ils enlèvent leur chapeau.
Alors j'ai tout essayé.|J'ai rangé ma chambre.|J'ai mangé des épinards.|J'ai demandé pardon à un pigeon.|Le papier n'a pas bougé.
Midi.|Tom.|Il lit.|Il relit.|Et il sourit.|« Je te le dis pour cent billes. »
J'ai payé.|Il a dit : « Plonger dans la fontaine. »|Un premier janvier.|J'ai plongé.
Le papier n'a pas bougé.|Et Tom filmait.
Là, j'ai levé les yeux, et j'ai lu le sien.|« Avoir un copain. »
J'aurais pu le crier devant tout le monde.|J'ai juste dit : « Elle est bonne. Viens. »
Il a sauté.|Et son papier est tombé.
Dix-huit heures.|Zoé.|Un bonnet enfoncé jusqu'aux yeux.
Elle lit mon front.|Elle ne rigole pas.|« C'est qui ? »|J'ai dit : « Qui quoi ? »|Elle est partie en courant.
Vingt-trois heures cinquante-huit.|Je la retrouve sur le pont.|« Zoé, s'il te plaît. Y a écrit quoi ? »
Elle a secoué la tête.|« Si je te la lis, je l'attrape. »|Et puis elle a réfléchi.|« Remarque, je l'ai déjà. »
Elle a enlevé son bonnet.|Sur son front, il y avait la même.|Mot pour mot.
« Lui dire que je l'aime. »
J'ai compris le croissant.
Vingt-trois heures cinquante-neuf.|Je regarde Zoé.|Zoé me regarde.|On a demandé en même temps : « C'est qui, toi ? »
Et on a répondu en même temps : « C'est… »"""
if __name__ == '__main__':
    S = [{'phrases': [[p, None] for p in l.split('|')]} for l in T.split('\n')]
    json.dump({'titre': 'Brumeville #9 : sur ton front', 'scenes': S}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ep9.json'), 'w'), ensure_ascii=False, indent=1)
    print(len(S), 'scènes', sum(len(p[0].split()) for s in S for p in s['phrases']), 'mots')
