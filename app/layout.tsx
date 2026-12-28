import type { Metadata, Viewport } from "next";
import { Fraunces, IBM_Plex_Sans } from "next/font/google";
import "./globals.css";
import { Ciel } from "./Composants";

// Titres en Fraunces : serif chaleureuse, bien plus lisible qu'Instrument Serif en petit et sur écran de téléphone.
const titre = Fraunces({ subsets: ["latin"], style: ["normal", "italic"], axes: ["opsz"], variable: "--f-titre" });
const texte = IBM_Plex_Sans({ subsets: ["latin"], weight: ["400", "500", "600"], variable: "--f-texte" });

export const metadata: Metadata = {
  title: "Ton année 2027 : ton horoscope et ta numérologie, mois par mois",
  description:
    "Ton mois de l'amour et ton chiffre de l'année 2027, calculés à partir de ta date de naissance. Aperçu gratuit, rapport complet en 2 minutes.",
  openGraph: {
    title: "Quel est ton mois de l'amour en 2027 ?",
    description: "Calculé avec ta date de naissance. Aperçu gratuit en 1 minute.",
    locale: "fr_FR",
    type: "website",
  },
};

export const viewport: Viewport = { themeColor: "#0b0e1a", colorScheme: "dark" };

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
