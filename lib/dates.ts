export const TZ = "Europe/Paris";
export const jourParis = (d: Date) => new Intl.DateTimeFormat("fr-CA", { timeZone: TZ }).format(d); // AAAA-MM-JJ

// Calcul sur la date seule, à midi UTC, pour ne pas glisser d'un jour au changement d'heure.
export function ajouterJours(jour: string, n: number): string {
  const d = new Date(`${jour}T12:00:00Z`);
  d.setUTCDate(d.getUTCDate() + n);
  return d.toISOString().slice(0, 10);
}
export const ecartJours = (a: string, b: string) => Math.round((Date.parse(`${b}T12:00:00Z`) - Date.parse(`${a}T12:00:00Z`)) / 86400000);
