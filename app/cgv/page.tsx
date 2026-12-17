import { LEGAL, PRIX_AFFICHE } from "@/lib/config";
export const metadata = { title: "Conditions générales de vente" };
export default function CGV() {
  return (
    <main className="page">
      <h1>Conditions générales de vente</h1>
      <p><strong>Vendeur.</strong> {LEGAL.nom}, micro-entreprise, SIRET {LEGAL.siret}, {LEGAL.adresse}, {LEGAL.email}.</p>
      <p><strong>Produit.</strong> « Ton année 2027 » est un rapport numérique personnalisé de divertissement, fondé sur l'astrologie et la numérologie et rédigé avec l'aide de l'intelligence artificielle. Il ne constitue pas un avis médical, juridique, financier ou psychologique et ne garantit aucun événement.</p>
      <p><strong>Prix.</strong> {PRIX_AFFICHE} TTC (TVA non applicable, article 293 B du CGI), payable par carte via Stripe.</p>
      <p><strong>Livraison.</strong> Le rapport est livré en ligne immédiatement après le paiement, et son lien est envoyé par email.</p>
      <p><strong>Droit de rétractation.</strong> Conformément à l'article L221-28 13° du Code de la consommation, le client demande l'exécution immédiate du contenu numérique et renonce expressément à son droit de rétractation dès la livraison du rapport. En cas de problème technique empêchant la livraison, le client est remboursé intégralement sur simple demande à {LEGAL.email}.</p>
      <p><strong>Réclamations et médiation.</strong> Toute réclamation peut être adressée à {LEGAL.email}. Le client peut aussi recourir gratuitement à un médiateur de la consommation.</p>
    </main>
  );
}
