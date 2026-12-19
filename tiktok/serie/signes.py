# Scripts de la série « Tu es [signe] ? Ton 2027 mois par mois ».
# Par signe : (article, couleur, hiver, printemps, été, automne, mois clé, raison du mois clé, mots-clés par saison)
S = {
"Bélier": ("le", "#d6452f",
 "De janvier à mars, Saturne s'installe chez toi pour de bon. Ça freine, ça teste ta patience, mais tout ce que tu poses maintenant va tenir.",
 "D'avril à juin, une personne plus posée te tend la main. Accepte-la : c'est le début d'un vrai projet.",
 "De juillet à septembre, l'amour devient sérieux. Fini les histoires qui t'épuisent, tu veux du vrai et tu le dis.",
 "D'octobre à décembre, ton travail paie enfin. Un contrat, une formation ou ton propre projet commence à rapporter.",
 "Octobre", "C'est là que tes efforts de l'année deviennent visibles.",
 [["Patience", "Fondations"], ["Soutien", "Projet"], ["Amour sérieux"], ["Argent", "Récompense"]]),
"Taureau": ("le", "#5c8f4a",
 "De janvier à mars, tu souffles enfin. Les grands chamboulements des dernières années s'éloignent.",
 "D'avril à juin, on te propose plus de responsabilités. Cette fois, tu négocies ton prix.",
 "De juillet à septembre, tout se joue à la maison : un déménagement, des travaux, ou une famille qui se recompose.",
 "D'octobre à décembre, l'amour devient doux et évident. Une relation sans prise de tête.",
 "Mai", "Ton anniversaire ouvre une période où l'argent et la confiance reviennent.",
 [["Calme", "Repos"], ["Promotion", "Ton prix"], ["Maison", "Famille"], ["Amour doux"]]),
"Gémeaux": ("les", "#e0a526",
 "De janvier à mars, une idée te trotte dans la tête : un nouveau métier, une nouvelle ville. Ne la laisse pas filer.",
 "D'avril à juin, tes amis jouent un grand rôle. C'est par eux que passe l'opportunité.",
 "De juillet à septembre, tout s'accélère. Uranus est dans ton signe et ce qui était bloqué se débloque en une semaine.",
 "D'octobre à décembre, tu attires des personnes très différentes de d'habitude. Et c'est voulu.",
 "Juin", "Ton anniversaire lance la plus grosse transformation de ton année.",
 [["Idée", "Nouveau départ"], ["Amis", "Opportunité"], ["Déblocage"], ["Rencontres"]]),
"Cancer": ("le", "#4a6fd1",
 "De janvier à mars, ton compte en banque se réveille. Une augmentation, un client ou une rentrée d'argent qu'on te devait.",
 "D'avril à juin, une vieille peur du manque commence à lâcher. Tu apprends à demander ce que tu vaux.",
 "De juillet à septembre, tu te fais plaisir : un voyage, un achat que tu repousses depuis longtemps.",
 "D'octobre à décembre, tes projets d'écriture, d'études ou de communication prennent de l'ampleur.",
 "Juillet", "C'est ton mois : tu récoltes tout ce que tu as semé.",
 [["Argent", "Rentrée"], ["Ta valeur"], ["Plaisir", "Voyage"], ["Études", "Projets"]]),
"Lion": ("le", "#d9a21b",
 "De janvier à mars, Jupiter est dans ton signe. Tu attires les regards et les propositions. Ose lancer ce que tu repousses.",
 "D'avril à juin, ce que tu as lancé décolle. Les bonnes personnes te remarquent.",
 "De juillet à septembre, le deux août, une éclipse totale de Soleil tombe pile dans ton signe. Une page se tourne.",
 "D'octobre à décembre, l'argent récompense ce que tu as osé au printemps.",
 "Août", "L'éclipse du deux août marque un vrai nouveau départ.",
 [["Chance", "Jupiter"], ["Succès"], ["Éclipse", "Nouvelle page"], ["Argent"]]),
"Vierge": ("la", "#3f8f6b",
 "De janvier à mars, tu travailles en coulisses. Tu ranges, tu prépares. Ce n'est pas du temps perdu.",
 "D'avril à juin, tu fais le tri dans tes relations. Tu gardes celles qui te font du bien.",
 "De juillet à septembre, le vingt-six juillet, Jupiter entre dans ton signe. Ça n'arrive que tous les douze ans.",
 "D'octobre à décembre, une rencontre ou un nouveau départ en amour. Léger, joyeux, simple.",
 "Septembre", "Ta meilleure rentrée depuis douze ans.",
 [["Coulisses", "Préparation"], ["Tri"], ["Jupiter", "Chance"], ["Amour"]]),
"Balance": ("la", "#d65a8f",
 "De janvier à mars, les relations floues s'arrêtent. Tu veux savoir où tu en es.",
 "D'avril à juin, un contrat ou une association importante se signe.",
 "De juillet à septembre, si tu es en couple, vous parlez enfin d'avenir. Si tu es célibataire, tu croises quelqu'un de stable.",
 "D'octobre à décembre, tu arrêtes de dire oui pour faire plaisir. Tu sais ce que tu veux, et qui tu veux.",
 "Octobre", "Ton anniversaire te donne le courage de choisir.",
 [["Clarté"], ["Contrat", "Association"], ["Engagement", "Rencontre"], ["Choix"]]),
"Scorpion": ("le", "#b8324a",
 "De janvier à mars, Jupiter brille sur ta carrière. Prépare la candidature, le projet, la demande.",
 "D'avril à juin, c'est ta fenêtre : promotion, reconnaissance ou projet qui décolle.",
 "De juillet à septembre, l'éclipse d'août secoue ta vie pro une dernière fois, pour mieux te placer.",
 "D'octobre à décembre, tes amitiés changent. Moins de monde, mais des gens vrais.",
 "Avril", "Le moment d'oser demander ce que tu veux au travail.",
 [["Carrière"], ["Promotion", "Reconnaissance"], ["Éclipse"], ["Vrais amis"]]),
"Sagittaire": ("le", "#e8683a",
 "De janvier à mars, la chance passe par l'ailleurs : un voyage, une formation, une personne d'une autre ville.",
 "D'avril à juin, ta créativité explose et l'amour devient plus léger, plus spontané.",
 "De juillet à septembre, on te fait une proposition qui ressemble enfin à tes valeurs.",
 "D'octobre à décembre, ta carrière prend le relais. Tes efforts sont vus par les bonnes personnes.",
 "Mars", "Le mois où tu dis oui à un départ qui change tout.",
 [["Voyage", "Formation"], ["Créativité", "Amour"], ["Proposition"], ["Carrière"]]),
"Capricorne": ("le", "#6b5a8e",
 "De janvier à mars, tu portes beaucoup. Pose une partie de ce poids, personne ne t'oblige à tout gérer.",
 "D'avril à juin, une rentrée d'argent inattendue t'aide à avancer.",
 "De juillet à septembre, tout se joue au foyer : déménagement, achat, ou une relation familiale qui se répare.",
 "D'octobre à décembre, une envie de voyage et d'apprendre te reprend. Suis-la.",
 "Juin", "Une rentrée d'argent qui change ta façon de voir l'année.",
 [["Lâcher prise"], ["Argent"], ["Maison", "Famille"], ["Voyage"]]),
"Verseau": ("le", "#2f9fb3",
 "De janvier à mars, l'éclipse du six février te pousse à prendre une décision sur toi que tu repousses depuis longtemps.",
 "D'avril à juin, tu changes, et les gens autour de toi doivent suivre ou partir.",
 "De juillet à septembre, tout se joue en amour : une rencontre importante, un engagement ou une rupture qui libère.",
 "D'octobre à décembre, tu attires des partenaires sérieux. Tu te sens plus libre que jamais.",
 "Février", "L'éclipse du six février, dans ton signe, lance ta transformation.",
 [["Éclipse", "Décision"], ["Changement"], ["Amour", "Engagement"], ["Liberté"]]),
"Poissons": ("les", "#7a6fd6",
 "De janvier à mars, tu respires. Les grosses épreuves de ces dernières années sont derrière toi.",
 "D'avril à juin, ton quotidien s'allège : nouveau rythme, nouveau travail, ou meilleure santé.",
 "De juillet à septembre, l'amour est très doux. Quelqu'un te choisit clairement, sans te faire douter.",
 "D'octobre à décembre, tu construis enfin une vraie sécurité financière.",
 "Juillet", "Le mois où l'amour devient une évidence.",
 [["Soulagement"], ["Nouveau rythme"], ["Amour"], ["Sécurité"]]),
}
SAISONS = ["Janvier → Mars", "Avril → Juin", "Juillet → Septembre", "Octobre → Décembre"]
def dit(s): return s.replace("2027", "deux mille vingt-sept")
# Version parlée : on raconte au lieu de lister (« Début d'année… » plutôt que « De janvier à mars, »).
ORAL = [("De janvier à mars, ", "Début d'année… "), ("D'avril à juin, ", "Au printemps, "),
        ("De juillet à septembre, ", "Cet été… "), ("D'octobre à décembre, ", "Et à l'automne, ")]
def oral(txt, k):
    a, b = ORAL[k]
    return b + txt[len(a):] if txt.startswith(a) else txt
def script(nom):
    art, coul, h, p, e, a, cle, raison, mots = S[nom]
    phr = lambda x: [x, dit(x) if "2027" in x else None]
    sc = [{"type": "intro", "signe": nom, "couleur": coul, "phrases": [phr(f"Attends… t'es {nom} ? Reste deux secondes, parce que ton 2027… il va te surprendre.")]}]
    for k, (lab, txt, m) in enumerate(zip(SAISONS, [h, p, e, a], mots)):
        sc.append({"type": "saison", "signe": nom, "couleur": coul, "label": lab, "mots": m, "phrases": [phr(oral(txt, k))]})
    sc.append({"type": "cle", "signe": nom, "couleur": coul, "mois": cle, "phrases": [phr(f"Et ton mois clé… c'est {cle.lower()}."), phr(raison)]})
    sc.append({"type": "outro", "signe": nom, "couleur": coul, "phrases": [phr("Après, ton année exacte dépend de ta date de naissance. Ton rapport complet, il est en lien dans la bio."), phr(f"Et si t'es {nom}, écris-le en commentaire.")]})
    return {"titre": f"Tu es {nom} ? Ton 2027", "scenes": sc}
if __name__ == "__main__":
    import json, sys, os
    os.makedirs(sys.argv[1], exist_ok=True)
    for n in S: json.dump(script(n), open(f"{sys.argv[1]}/{n}.json", "w"), ensure_ascii=False, indent=1)
