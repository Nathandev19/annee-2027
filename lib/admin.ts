import { createHash, timingSafeEqual } from "node:crypto";
import { cookies } from "next/headers";

export const COOKIE_ADMIN = "admin2027";

// Le cookie contient une empreinte du mot de passe, jamais le mot de passe lui-même.
export function empreinte(mdp: string) {
  return createHash("sha256").update(`ton2027-admin:${mdp}`).digest("hex");
}

export function motDePasseOk(mdp: string): boolean {
  const attendu = process.env.ADMIN_MOT_DE_PASSE;
  if (!attendu) return false;
  const a = Buffer.from(empreinte(mdp));
  const b = Buffer.from(empreinte(attendu));
  return a.length === b.length && timingSafeEqual(a, b);
}

export async function estAdmin(): Promise<boolean> {
  const attendu = process.env.ADMIN_MOT_DE_PASSE;
  if (!attendu) return false;
  const v = (await cookies()).get(COOKIE_ADMIN)?.value ?? "";
  const a = Buffer.from(v);
  const b = Buffer.from(empreinte(attendu));
  return a.length === b.length && timingSafeEqual(a, b);
}
