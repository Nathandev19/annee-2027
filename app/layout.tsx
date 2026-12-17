import type { Metadata } from "next";
import { Instrument_Serif, IBM_Plex_Sans } from "next/font/google";
import "./globals.css";
import { Ciel } from "./Composants";

const titre = Instrument_Serif({ subsets: ["latin"], weight: "400", style: ["normal", "italic"], variable: "--f-titre" });
const texte = IBM_Plex_Sans({ subsets: ["latin"], weight: ["400", "500", "600"], variable: "--f-texte" });

export const metadata: Metadata = {
  title: "Ton année 2027 : ton horoscope et ta numérologie, mois par mois",
  description:
    "Ton chiffre de l'année et ta courbe d'énergie 2027, calculés à partir de ta date de naissance. Aperçu gratuit, rapport complet en 2 minutes.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="fr" className={`${titre.variable} ${texte.variable}`}>
      <body>
        <Ciel />
        {children}
      </body>
    </html>
  );
}
