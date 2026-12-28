import path from "node:path";
import { Document, Font, Page, Svg, Circle, Line, Rect, StyleSheet, Text, View, renderToBuffer } from "@react-pdf/renderer";
import { CONSTELLATIONS, Profil, SENS_ANNEE, profilDepuis } from "./astro";
import type { Rapport } from "./report";
export { nomFichierPdf } from "./fichier";

// Vrai fichier PDF généré côté serveur (plus de boîte d'impression).
const POLICES = path.join(process.cwd(), "polices");
Font.register({
  family: "Titre",
  fonts: [
    { src: path.join(POLICES, "InstrumentSerif-Regular.ttf") },
    { src: path.join(POLICES, "InstrumentSerif-Italic.ttf"), fontStyle: "italic" },
  ],
});
Font.register({
  family: "Texte",
  fonts: [
    { src: path.join(POLICES, "IBMPlexSans-Regular.woff") },
    { src: path.join(POLICES, "IBMPlexSans-Medium.woff"), fontWeight: 500 },
    { src: path.join(POLICES, "IBMPlexSans-SemiBold.woff"), fontWeight: 600 },
  ],
});
// Pas de césure automatique (elle est pensée pour l'anglais).
Font.registerHyphenationCallback((mot) => [mot]);

const NUIT = "#0b0e1a";
const NUIT_2 = "#131729";
const ENCRE = "#ece4d2";
const GRIS = "#a19fae";
const FILET = "#2f3242";
const OR = "#c9a76a";
const ETOILE = "#fff6e0";
const ACCENTS: Record<string, string> = { Feu: "#f08a5d", Terre: "#8cc8a0", Air: "#e6c66e", Eau: "#8fb0ff" };
const SAISONS = ["Hiver", "Printemps", "Été", "Automne"];
const COURT = ["J", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N", "D"];

const s = StyleSheet.create({
  page: { backgroundColor: NUIT, color: ENCRE, fontFamily: "Texte", fontSize: 10, lineHeight: 1.55, paddingTop: 40, paddingBottom: 48, paddingHorizontal: 34 },
  couv: { backgroundColor: NUIT, color: ENCRE, fontFamily: "Texte", padding: 18 },
  cadre: { flex: 1, borderWidth: 1, borderColor: OR, padding: 8 },
  cadreInt: { flex: 1, borderWidth: 0.5, borderColor: "#5d5238", alignItems: "center", justifyContent: "center", paddingHorizontal: 26 },
  petit: { fontSize: 8.5, color: GRIS, letterSpacing: 0.4 },
  orPetit: { fontSize: 9.5, color: OR, letterSpacing: 1.5 },
  h1: { fontFamily: "Titre", fontSize: 29, lineHeight: 1.1, textAlign: "center", marginTop: 6 },
  accroche: { fontFamily: "Titre", fontStyle: "italic", fontSize: 14, lineHeight: 1.3, textAlign: "center", color: ENCRE, marginTop: 10 },
  h2: { fontFamily: "Titre", fontSize: 23, lineHeight: 1.15, marginBottom: 10 },
  h3: { fontFamily: "Titre", fontSize: 18, lineHeight: 1.2, marginBottom: 4 },
  p: { marginBottom: 8 },
  section: { marginTop: 20, paddingTop: 14, borderTopWidth: 0.5, borderTopColor: FILET },
  fiche: { flexDirection: "row", flexWrap: "wrap", borderTopWidth: 0.5, borderLeftWidth: 0.5, borderColor: FILET },
  ficheCase: { width: "50%", padding: 10, borderRightWidth: 0.5, borderBottomWidth: 0.5, borderColor: FILET },
  ficheVal: { fontFamily: "Titre", fontSize: 22, lineHeight: 1.2 },
  moisBloc: { marginTop: 22, paddingTop: 18, borderTopWidth: 0.5, borderTopColor: FILET },
  moisBlocHaut: { marginTop: 4 },
  conseil: { marginTop: 4, flexDirection: "row" },
  filetOr: { width: 1.5, backgroundColor: OR, marginRight: 9 },
  conseilTexte: { flex: 1, fontFamily: "Titre", fontStyle: "italic", fontSize: 12.5, lineHeight: 1.35 },
  saison: { fontFamily: "Titre", fontStyle: "italic", fontSize: 15, color: OR, marginTop: 18 },
  dateLigne: { flexDirection: "row", paddingVertical: 7, borderBottomWidth: 0.5, borderBottomColor: FILET },
  pied: { position: "absolute", bottom: 20, left: 34, right: 34, fontSize: 8, color: GRIS },
});

function Paragraphes({ texte }: { texte: string }) {
  return (
    <>
      {texte.split(/\n\s*\n/).map((p, i) => (
        <Text key={i} style={s.p}>{p}</Text>
      ))}
    </>
  );
}

function Constellation({ signe, taille }: { signe: string; taille: number }) {
  const c = CONSTELLATIONS[signe];
  if (!c) return null;
  return (
    <Svg viewBox="-6 -6 112 112" width={taille} height={taille}>
      {c.l.map(([a, b], i) => (
        <Line key={`l${i}`} x1={c.e[a][0]} y1={c.e[a][1]} x2={c.e[b][0]} y2={c.e[b][1]} stroke={OR} strokeWidth={0.5} strokeOpacity={0.7} />
      ))}
      {c.e.map(([x, y, e], i) =>
        e === 3 ? (
          <Circle key={`h${i}`} cx={x} cy={y} r={5} fill={OR} fillOpacity={0.18} />
        ) : null,
      )}
      {c.e.map(([x, y, e], i) => (
        <Circle key={`e${i}`} cx={x} cy={y} r={0.9 + e * 0.75} fill={ETOILE} />
      ))}
    </Svg>
  );
}

// Champ d'étoiles fixe (pseudo-aléatoire, identique à chaque génération).
function Etoiles({ l, h, n }: { l: number; h: number; n: number }) {
  let g = 7;
  const r = () => ((g = (g * 16807) % 2147483647) / 2147483647);
  return (
    <Svg width={l} height={h} style={{ position: "absolute", top: 0, left: 0 }} fixed>
      {Array.from({ length: n }, (_, i) => (
        <Circle key={i} cx={r() * l} cy={r() * h} r={0.3 + r() * 0.8} fill={ETOILE} fillOpacity={0.15 + r() * 0.45} />
      ))}
    </Svg>
  );
}

function Courbe({ energies, accent }: { energies: number[]; accent: string }) {
  const max = Math.max(...energies);
  return (
    <View>
      <Svg width={348} height={80}>
        {energies.map((e, i) => (
          <Rect key={i} x={i * 29 + 5} y={80 - e * 15} width={19} height={e * 15} fill={e === max ? accent : "#3a3d4f"} />
        ))}
      </Svg>
      <View style={{ flexDirection: "row", marginTop: 4 }}>
        {COURT.map((m, i) => (
          <Text key={i} style={{ width: 29, textAlign: "center", fontSize: 7.5, color: energies[i] === max ? accent : GRIS, paddingRight: 0 }}>{m}</Text>
        ))}
      </View>
    </View>
  );
}

function Niveau({ n, accent }: { n: number; accent: string }) {
  // Carrés en View (un Svg dans un bloc insécable fait planter le rendu quand le bloc change de page).
  return (
    <View style={{ flexDirection: "row" }}>
      {Array.from({ length: 5 }, (_, i) => (
        <View key={i} style={{ width: 7, height: 7, marginLeft: 3, borderWidth: 0.6, borderColor: i < n ? accent : GRIS, backgroundColor: i < n ? accent : "transparent" }} />
      ))}
    </View>
  );
}

function Pied({ prenom }: { prenom: string }) {
  return (
    // Pas de numéro de page : le rendu de react-pdf plante avec un pied numéroté et des sauts de page.
    <Text style={s.pied} fixed>Ton année 2027 · {prenom}</Text>
  );
}

function DocRapport({ p, dateNaissance, r }: { p: Profil; dateNaissance: string; r: Rapport }) {
  const accent = ACCENTS[p.signe.element] ?? OR;
  const energies = r.mois.map((m) => m.energie);
  const [aaaa, mm, jj] = dateNaissance.split("-");
  const forts = r.mois.filter((m) => m.energie === Math.max(...energies)).map((m) => m.mois.toLowerCase());
  return (
    <Document title={`Ton année 2027 · ${p.prenom}`} author="Ton année 2027" language="fr">
      {/* Couverture */}
      <Page size="A5" style={s.couv}>
        <Etoiles l={420} h={595} n={120} />
        <View style={s.cadre}>
          <View style={s.cadreInt}>
            <Text style={s.orPetit}>{p.prenom.toUpperCase()} · 2027</Text>
            <View style={{ marginVertical: 16 }}><Constellation signe={p.signe.nom} taille={150} /></View>
            <Text style={{ fontFamily: "Titre", fontSize: 20 }}>{p.signe.nom}</Text>
            <Text style={{ fontFamily: "Titre", fontSize: 72, lineHeight: 1, color: OR, marginTop: 4 }}>{p.anneePersonnelle}</Text>
            <Text style={[s.petit, { marginBottom: 20 }]}>Année personnelle</Text>
            <Text style={s.h1}>{r.titre}</Text>
            <Text style={s.accroche}>{r.accroche}</Text>
            <Text style={[s.petit, { marginTop: 24 }]}>Né·e le {jj}/{mm}/{aaaa}</Text>
          </View>
        </View>
      </Page>

      {/* Corps */}
      <Page size="A5" style={s.page} wrap>
        <Etoiles l={420} h={595} n={45} />
        <Pied prenom={p.prenom} />

        <View style={s.fiche}>
          <View style={s.ficheCase}>
            <Text style={s.petit}>Signe</Text>
            <Text style={s.ficheVal}>{p.signe.nom}</Text>
            <Text style={s.petit}>Gouverné par {p.signe.planete}</Text>
          </View>
          <View style={s.ficheCase}>
            <Text style={s.petit}>Année personnelle 2027</Text>
            <Text style={[s.ficheVal, { color: accent }]}>{p.anneePersonnelle}</Text>
            <Text style={s.petit}>{SENS_ANNEE[p.anneePersonnelle].split(" : ")[0]}</Text>
          </View>
          <View style={s.ficheCase}>
            <Text style={s.petit}>Chemin de vie</Text>
            <Text style={s.ficheVal}>{p.cheminDeVie}</Text>
            <Text style={s.petit}>Calculé sur ta date complète</Text>
          </View>
          <View style={s.ficheCase}>
            <Text style={s.petit}>Élément</Text>
            <Text style={s.ficheVal}>{p.signe.element}</Text>
            <Text style={s.petit}>Chiffres fétiches : {p.chiffres.join(", ")}</Text>
          </View>
        </View>

        <View style={{ marginTop: 26 }}><Paragraphes texte={r.introduction} /></View>

        {r.moisCle && (
          <View style={[s.section, { borderTopWidth: 0, marginTop: 0 }]} break>
            <Text style={s.orPetit}>{`Ton ${r.moisCle.nom} · ${r.moisCle.mois}`.toUpperCase()}</Text>
            <Text style={[s.h2, { marginTop: 6 }]}>{r.moisCle.titre}</Text>
            <Text style={s.h3}>D'ici là</Text>
            <Paragraphes texte={r.moisCle.avant} />
            <Text style={s.h3}>Pendant ce mois</Text>
            <View style={[s.conseil, { marginBottom: 8 }]}><View style={s.filetOr} /><Text style={s.conseilTexte}>Ta date à retenir : {r.moisCle.date}</Text></View>
            <Paragraphes texte={r.moisCle.pendant} />
            <Text style={s.h3}>Ensuite</Text>
            <Paragraphes texte={r.moisCle.apres} />
          </View>
        )}

        <View style={[s.section, { borderTopWidth: 0, marginTop: 0 }]} break>
          <Text style={{ fontFamily: "Titre", fontSize: 44, lineHeight: 1, color: accent }}>{p.anneePersonnelle}</Text>
          <Text style={s.h2}>Ton année personnelle {p.anneePersonnelle}</Text>
          <Paragraphes texte={r.anneePersonnelle} />
        </View>

        <View style={[s.section, { flexDirection: "row" }]} wrap={false}>
          <View style={{ width: "50%" }}>
            <Text style={s.petit}>Ton mot de l'année</Text>
            <Text style={{ fontFamily: "Titre", fontStyle: "italic", fontSize: 30, color: OR }}>{r.motDeLAnnee}</Text>
          </View>
          <View style={{ width: "50%" }}>
            <Text style={s.petit}>Tes chiffres fétiches</Text>
            <Text style={{ fontFamily: "Titre", fontSize: 30 }}>{p.chiffres.join("  ")}</Text>
          </View>
        </View>

        <View style={s.section} wrap={false}>
          <Text style={s.h2}>Ton énergie, mois par mois</Text>
          <Courbe energies={energies} accent={accent} />
          <Text style={[s.petit, { marginTop: 8 }]}>Tes mois forts : {forts.join(", ")}.</Text>
        </View>

        <View style={[s.section, { borderTopWidth: 0, marginTop: 0 }]} break>
          <Text style={s.h2}>Tes douze mois</Text>
        </View>
        {r.mois.map((m, i) => (
          // Deux mois par page : mise en page de livret, sans mois coupé en deux.
          <View key={m.mois} style={i % 2 === 0 ? s.moisBlocHaut : s.moisBloc} break={i % 2 === 0 && i > 0}>
            <View style={{ flexDirection: "row", justifyContent: "space-between", alignItems: "center", marginBottom: 2 }}>
              <Text style={{ fontSize: 9.5, fontWeight: 600 }}>
                {m.mois}
                {i % 3 === 0 ? <Text style={{ fontFamily: "Titre", fontStyle: "italic", fontWeight: 400, color: OR, fontSize: 11 }}>{`   ${SAISONS[i / 3]}`}</Text> : null}
              </Text>
              <Niveau n={m.energie} accent={accent} />
            </View>
            <Text style={s.h3}>{m.titre}</Text>
            <Text style={s.p}>{m.texte}</Text>
            <View style={s.conseil}><View style={s.filetOr} /><Text style={s.conseilTexte}>{m.conseil}</Text></View>
          </View>
        ))}

        <View style={[s.section, { borderTopWidth: 0, marginTop: 0 }]} break><Text style={s.h2}>Amour</Text><Paragraphes texte={r.amour} /></View>
        <View style={s.section} wrap={false}><Text style={s.h2}>Argent et travail</Text><Paragraphes texte={r.argent} /></View>
        <View style={s.section} wrap={false}><Text style={s.h2}>Énergie</Text><Paragraphes texte={r.energie} /></View>

        <View style={s.section} wrap={false}>
          <Text style={s.h2}>Tes 5 dates clés</Text>
          {r.datesCles.map((d) => (
            <View key={d.date} style={s.dateLigne}>
              <Text style={{ width: 88, fontFamily: "Titre", fontSize: 14, color: OR }}>{d.date}</Text>
              <Text style={{ flex: 1 }}>{d.pourquoi}</Text>
            </View>
          ))}
        </View>

        <View style={[s.section, { flexDirection: "row" }]} wrap={false}>
          {[["À laisser en 2026", r.aLacher], ["À oser en 2027", r.aOser]].map(([titre, liste]) => (
            <View key={titre as string} style={{ width: "50%", paddingRight: 14 }}>
              <Text style={s.h3}>{titre as string}</Text>
              {(liste as string[]).map((x) => (
                <View key={x} style={{ flexDirection: "row", marginTop: 4 }}>
                  <Text style={{ color: OR, width: 12 }}>·</Text>
                  <Text style={{ flex: 1 }}>{x}</Text>
                </View>
              ))}
            </View>
          ))}
        </View>

        <View style={[s.section, { backgroundColor: NUIT_2, padding: 22, borderTopWidth: 0 }]} wrap={false}>
          {r.messageFinal.split(/\n\s*\n/).map((x, i) => (
            <Text key={i} style={{ fontFamily: "Titre", fontStyle: "italic", fontSize: 14, lineHeight: 1.45, marginBottom: 8 }}>{x}</Text>
          ))}
        </View>

        <Text style={[s.petit, { marginTop: 24 }]}>
          Contenu de divertissement fondé sur l'astrologie et la numérologie. Il ne remplace aucun avis médical, juridique ou financier.
        </Text>
      </Page>
    </Document>
  );
}

export async function pdfRapport(prenom: string, dateNaissance: string, contenu: Rapport): Promise<Buffer> {
  const p = profilDepuis(prenom, dateNaissance);
  return renderToBuffer(<DocRapport p={p} dateNaissance={dateNaissance} r={contenu} />);
}
