import { connexion } from "./actions";
import { Exclure } from "./Client";

export function Connexion({ titre, vers, refus }: { titre: string; vers: string; refus: boolean }) {
  return (
    <main className="admin connexion">
      <Exclure />
      <h1>{titre}</h1>
      <form action={connexion}>
        <input type="hidden" name="vers" value={vers} />
        <input type="password" name="mdp" placeholder="Mot de passe" autoFocus autoComplete="current-password" />
        <button className="bouton">Entrer</button>
        {refus && <p className="erreur">Mauvais mot de passe.</p>}
      </form>
    </main>
  );
}
