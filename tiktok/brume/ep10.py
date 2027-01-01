# Écrit ep10.json (scènes et phrases) à partir du texte : une ligne = une scène, « | » sépare les phrases.
import json, os
T = """Dans cette ville, si tu mens à quelqu'un, il ne te voit plus jamais.|Un seul mensonge, et pour lui, tu n'existes plus.
Papi a dit à mamie : « Non, j'ai pas touché au gâteau. »|Ça fait onze ans.|Elle accuse toujours le chat.
Le maire, lui, a dit à toute la ville : « Je travaille beaucoup. »|Depuis, on cherche le maire.
Moi, c'est Lou, dix ans.|Samedi, je veux monter dans la grande roue avec Zoé.
Mais vendredi, Zoé chante au spectacle.|Et Zoé chante… comment dire.|L'an dernier, les pigeons ont changé de ville.
Et chaque année, après, elle demande à tout le monde : « Alors, c'était bien ? »|Il y a deux ans, j'ai couru aux toilettes.|L'an dernier, j'ai sauté par la fenêtre.|Du rez-de-chaussée.|Mais quand même.
Et puis, il y a Tom.|Tom ment comme il respire.|Ses profs ne le voient plus.|Zéro devoir depuis le CE2.|Et lui aussi, il a deux tickets pour la grande roue.
Mercredi, je m'entraîne devant le miroir.|« Zoé, c'était… fort. »
Jeudi, je m'entraîne sur mamie.|« C'était… long ? »|Le chat fait non de la tête.
Vendredi, dix-huit heures.|Deux cents personnes dans la salle.|Zoé entre.|Elle regarde les chaises, et elle baisse les yeux.
Puis elle chante.|Un projecteur explose.|Le prof de musique pleure.|Pas de joie.
Dernière note.|Tom court plus vite que moi.|Il monte sur scène avec cinquante roses.|« Zoé, c'était magnifique ! »
Pouf.|Les roses tombent par terre.|Zoé regarde à travers lui.|« Tom ? »
Il saute, il crie, il agite les bras.|Elle ne le verra plus jamais.
C'est mon tour.|Si je mens, je disparais.|Si je dis la vérité, la grande roue, je la fais tout seul.
Je monte.|Zoé est assise au bord de la scène.|Elle me sourit.|« T'es gentil d'être venu, Lou.|Il n'y a jamais personne. »
Jamais personne ?|Je me retourne.|Deux cents personnes nous regardent.
La directrice.|Le facteur.|La boulangère.|Ils sont là tous les ans.|Et tous les ans, ils lui disent : « Bravo ! »
Alors elle, depuis trois ans, elle chante devant des chaises vides.
Dans la salle, tout le monde me fait signe : dis oui.|Même Tom.
Zoé me prend la main.|« Il ne me reste que toi.|Alors dis-moi la vérité.|C'était bien ? »
Je la regarde.|Je respire.|« Zoé, c'était… »"""
if __name__ == '__main__':
    S = [{'phrases': [[p, None] for p in l.split('|')]} for l in T.split('\n')]
    json.dump({'titre': 'Brumeville #10 : si tu mens', 'scenes': S}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ep10.json'), 'w'), ensure_ascii=False, indent=1)
    print(len(S), 'scènes', sum(len(p[0].split()) for s in S for p in s['phrases']), 'mots')
