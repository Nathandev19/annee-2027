import type { Metadata } from "next";
import { Cormorant_Garamond, Inter } from "next/font/google";
import "./globals.css";

const titre = Cormorant_Garamond({ subsets: ["latin"], weight: ["500", "600"], variable: "--f-titre" });
const texte = Inter({ subsets: ["latin"], variable: "--f-texte" });

export const metadata: Metadata = {
  title: "Ton année 2027 : ton horoscope personnalisé, mois par mois",
  description:
    "Ton signe, ta numérologie et ton année personnelle réunis dans un rapport complet sur 2027 : amour, argent, énergie et dates clés. Reçu en 2 minutes.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="fr" className={`${titre.variable} ${texte.variable}`}>
      <body>{children}</body>
    </html>
  );
}
