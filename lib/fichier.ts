export function nomFichierPdf(prenom: string): string {
  const propre = prenom.normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/[^A-Za-z0-9]+/g, "-").replace(/^-|-$/g, "");
  return `Ton-annee-2027${propre ? "-" + propre : ""}.pdf`;
}
