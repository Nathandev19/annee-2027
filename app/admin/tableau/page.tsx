import type { Metadata } from "next";
import { Figtree, Gabarito } from "next/font/google";
import { redirect } from "next/navigation";
import { after } from "next/server";
import { estAdmin } from "@/lib/admin";
import { relever } from "@/lib/buffer";
import { PROJETS } from "@/lib/projets";
import { chargerTableau } from "@/lib/tableau";
import { Exclure } from "../Client";
import { Connexion } from "../Connexion";
import { Tableau } from "./Tableau";
import "../admin.css";
import "./tableau.css";

export const metadata: Metadata = { title: "Mes projets", robots: { index: false, follow: false } };
export const dynamic = "force-dynamic";
export const maxDuration = 60;

const texte = Figtree({ subsets: ["latin"], weight: ["400", "600"], variable: "--t-texte" });
const titre = Gabarito({ subsets: ["latin"], weight: ["500", "700"], variable: "--t-titre" });

export default async function Page({ searchParams }: { searchParams: Promise<{ refus?: string }> }) {
  const { refus } = await searchParams;
  if (!(await estAdmin())) return <Connexion titre="Mes projets" vers="/admin/tableau" refus={!!refus} />;

  const donnees = await chargerTableau();
  if (donnees.buffer === "attente") {
    // Toute première ouverture : on attend Buffer plutôt que de montrer une page sans vidéos.
    // On recharge ensuite la page, car Next garde en mémoire les lectures identiques d'un même rendu.
    if (await relever()) redirect("/admin/tableau");
  } else {
    after(relever);
  }
  return (
    <div className={`tdb ${texte.variable} ${titre.variable}`}>
      <Exclure />
      <Tableau projets={PROJETS} donnees={donnees} />
    </div>
  );
}
