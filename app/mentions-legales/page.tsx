import { LEGAL } from "@/lib/config";
export const metadata = { title: "Mentions légales" };
export default function Mentions() {
  return (
    <main className="page">
      <h1>Mentions légales</h1>
      <p>Éditeur : {LEGAL.nom}, entrepreneur individuel (micro-entreprise). SIRET : {LEGAL.siret}. Adresse : {LEGAL.adresse}. Contact : {LEGAL.email}.</p>
      <p>Hébergement : Vercel Inc., 440 N Barranca Ave #4133, Covina, CA 91723, États-Unis.</p>
      <p>Données personnelles : prénom, date de naissance et email servent à produire et envoyer ton rapport ou ton aperçu. Si tu demandes l'aperçu gratuit par email, ton adresse sert aussi à t'envoyer quelques emails de Ton année 2027, avec un lien de désinscription dans chacun. Les emails partent par Resend. Les paiements sont traités par Stripe. Le texte est généré avec l'aide de l'intelligence artificielle (OpenAI). Tu peux demander la suppression de tes données à {LEGAL.email}.</p>
    </main>
  );
}
