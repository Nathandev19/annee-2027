import type { Metadata } from "next";
import Link from "next/link";
import { LEGAL } from "@/lib/config";

export const metadata: Metadata = { title: "Désinscription · Ton année 2027", robots: { index: false, follow: false } };

// Un bouton plutôt qu'une désinscription à l'ouverture : les messageries visitent les liens toutes seules.
export default async function Desinscription({ searchParams }: { searchParams: Promise<{ c?: string; r?: string; fait?: string; echec?: string }> }) {
  const { c, r, fait, echec } = await searchParams;
  return (
    <main className="page">
      <div className="marque"><Link href="/"><strong>Ton année 2027</strong></Link></div>
      <div className="ecran centre">
        {fait ? (
          <>
            <h2>C'est fait</h2>
            <p>Tu ne recevras plus d'emails de Ton année 2027.</p>
          </>
        ) : echec || !c ? (
          <>
            <h2>Ça n'a pas marché</h2>
            <p>Écris « stop » à <a href={`mailto:${LEGAL.email}?subject=stop`}>{LEGAL.email}</a> et on te retire de la liste.</p>
          </>
        ) : (
          <>
            <h2>Ne plus recevoir nos emails&nbsp;?</h2>
            <form action="/api/desinscription" method="post">
              <input type="hidden" name="c" value={c} />
              <input type="hidden" name="r" value={r ?? ""} />
              <button className="bouton bouton-large" type="submit">Me désinscrire</button>
            </form>
          </>
        )}
      </div>
    </main>
  );
}
