// Portrait 2027 de chaque signe, montré gratuitement dès l'appui sur le signe (accueil).
// Écrit à l'avance : aucun appel à l'IA. Les passages de planètes sont ceux du ciel réel de 2027
// (zodiaque tropical, heure de Paris) : recalculer les dates avant de changer d'année.
export type Portrait = { phrase: string; annee: string; piege: string; date: string };

export const PORTRAITS: Record<string, Portrait> = {
  Bélier: {
    phrase: "Je fonce d'abord, je réfléchis en route.",
    annee: "Saturne reste dans ton signe toute l'année. Il te demande de choisir un seul projet et d'y revenir chaque semaine, même quand l'excitation retombe.",
    piege: "Tout lancer en janvier et te lasser en mars.",
    date: "Du 20 avril au 14 mai, Vénus passe en Bélier. Dis à quelqu'un que tu l'apprécies, sans détour.",
  },
  Taureau: {
    phrase: "Je mets du temps à dire oui, mais quand c'est oui, c'est oui.",
    annee: "Cette année te pousse à faire le tri. Ce que tu gardes par habitude prend la place de ce qui te ferait vraiment plaisir.",
    piege: "Attendre d'avoir toutes les garanties avant de bouger.",
    date: "Du 14 mai au 8 juin, Vénus, ta planète, est chez toi. Fais la demande que tu repousses.",
  },
  Gémeaux: {
    phrase: "J'ai changé d'avis, mais écoute, j'ai une bonne raison.",
    annee: "Uranus est dans ton signe toute l'année. Tes envies changent vite et tes proches ont du mal à suivre. Préviens-les avant de tout réorganiser.",
    piege: "Garder dix portes ouvertes pour ne jamais en choisir une.",
    date: "Du 8 juin au 3 juillet, Vénus passe en Gémeaux. Réponds au message que tu as laissé en attente.",
  },
  Cancer: {
    phrase: "Je dis que ça va. Regarde mieux.",
    annee: "En 2027, tu apprends à demander. Les gens qui t'aiment ne devinent pas tout, et ils sont souvent soulagés quand tu leur dis de quoi tu as besoin.",
    piege: "T'occuper de tout le monde, puis leur en vouloir en silence.",
    date: "Du 3 au 27 juillet, Vénus passe en Cancer. Invite chez toi la personne qui te manque.",
  },
  Lion: {
    phrase: "Je n'ai pas besoin qu'on m'admire. Mais si tu veux le faire, vas-y.",
    annee: "Jupiter est dans ton signe jusqu'au 26 juillet. C'est la moitié de l'année pour te montrer : envoie ta candidature, présente ton idée, publie ce que tu gardes pour toi.",
    piege: "Faire semblant que tout va bien parce qu'on compte sur toi.",
    date: "Le 2 août, une éclipse totale de Soleil a lieu en Lion. Note ce que tu veux avoir terminé d'ici là.",
  },
  Vierge: {
    phrase: "J'avais remarqué. J'attendais juste que tu m'en parles.",
    annee: "Jupiter entre dans ton signe le 26 juillet et y reste jusqu'à la fin de l'année. Range et prépare au printemps, puis lance-toi pendant l'été.",
    piege: "Corriger un détail de plus au lieu d'envoyer.",
    date: "Du 20 août au 14 septembre, Vénus passe en Vierge. Accepte un compliment sans répondre « oui, mais ».",
  },
  Balance: {
    phrase: "Moi, ça m'est égal. En fait non, pas du tout.",
    annee: "2027 te demande de dire ta préférence à voix haute. Le restaurant, le week-end, la relation : ton avis compte autant que celui des autres.",
    piege: "Dire oui pour avoir la paix, puis y penser toute la nuit.",
    date: "Du 14 septembre au 8 octobre, Vénus, ta planète, est chez toi. Dis clairement ce que tu attends de l'autre.",
  },
  Scorpion: {
    phrase: "Je n'oublie rien. Le bon non plus.",
    annee: "Cette année, tu fais confiance à moins de monde, mais mieux. Une conversation franche peut régler ce que des mois de silence ont laissé traîner.",
    piege: "Tester quelqu'un au lieu de lui poser la question.",
    date: "Du 8 octobre au 1er novembre, Vénus passe en Scorpion. Montre ce que tu ressens avant qu'on te le demande.",
  },
  Sagittaire: {
    phrase: "Je ne fuis pas, j'ai juste déjà regardé les billets.",
    annee: "Tu auras envie d'ailleurs, et ce n'est pas un défaut. L'année te réussit mieux si tu poses une date et un budget au lieu d'une idée vague.",
    piege: "Promettre avec enthousiasme et oublier le lendemain.",
    date: "Du 7 janvier au 3 février, Vénus passe en Sagittaire. Dis oui à une invitation que tu aurais refusée.",
  },
  Capricorne: {
    phrase: "Je me reposerai quand j'aurai fini. Je n'ai jamais fini.",
    annee: "En 2027, tu regardes enfin ce que tu as déjà construit. Tu peux garder ton ambition et rendre une partie de ce que tu portes pour les autres.",
    piege: "Confondre « je gère » et « je suis bien ».",
    date: "Du 3 février au 1er mars, Vénus passe en Capricorne. Bloque une soirée pour ne rien faire d'utile.",
  },
  Verseau: {
    phrase: "Je t'aime beaucoup, mais laisse-moi mon espace.",
    annee: "Pluton est dans ton signe toute l'année. Certaines habitudes ne te ressemblent plus, et tu as le droit de les arrêter sans te justifier.",
    piege: "Prendre de la distance et croire que l'autre a compris pourquoi.",
    date: "Le 6 février, une éclipse de Soleil a lieu en Verseau. Écris ce que tu veux commencer cette année.",
  },
  Poissons: {
    phrase: "Je l'ai senti dès le début. J'ai quand même donné une chance.",
    annee: "Cette année, ton intuition a besoin de limites. Tu peux comprendre quelqu'un sans tout lui pardonner, et l'aider sans t'oublier.",
    piege: "T'attacher à ce que l'autre pourrait devenir.",
    date: "Du 26 mars au 20 avril, Vénus passe en Poissons. Fais lire ou écouter ce que tu crées dans ton coin.",
  },
};
