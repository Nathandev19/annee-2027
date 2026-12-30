import Link from "next/link";
import { LEGAL } from "@/lib/config";

export const metadata = { title: { absolute: "Confidentialité, Brumeville Publication" }, description: "Les données utilisées par l'outil Brumeville Publication.", robots: { index: false } };

export default function Confidentialite() {
  return (
    <main className="page">
      <h1>Confidentialité de Brumeville Publication</h1>
      <p>Éditeur et contact : {LEGAL.nom}, {LEGAL.email}.</p>
      <h2>Données utilisées</h2>
      <p>L&apos;outil accède à un seul compte Google, celui de la chaîne Brumeville, avec l&apos;accord de son propriétaire. Il lit le nom de la chaîne et l&apos;état de ses vidéos, et il y envoie nos vidéos avec leur titre et leur description.</p>
      <p>Il ne collecte aucune donnée sur les spectateurs.</p>
      <h2>Conservation et partage</h2>
      <p>L&apos;autorisation donnée par Google est gardée dans l&apos;espace privé où tourne l&apos;outil, chez notre prestataire technique, et ne sert qu&apos;à publier sur la chaîne. Aucune donnée du compte n&apos;est vendue ni utilisée pour de la publicité.</p>
      <h2>Services de l&apos;API YouTube</h2>
      <p>L&apos;outil utilise les services de l&apos;API YouTube, soumis aux <a href="https://www.youtube.com/t/terms">conditions d&apos;utilisation de YouTube</a> et aux <a href="https://policies.google.com/privacy">règles de confidentialité de Google</a>.</p>
      <h2>Retirer l&apos;accès</h2>
      <p>L&apos;accès se retire à tout moment depuis les <a href="https://myaccount.google.com/permissions">autorisations du compte Google</a>. Pour faire supprimer des données, écris à {LEGAL.email}.</p>
      <p><Link href="/brumeville">Retour</Link></p>
    </main>
  );
}
