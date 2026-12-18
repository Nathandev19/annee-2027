"use server";
import { cookies } from "next/headers";
import { redirect } from "next/navigation";
import { COOKIE_ADMIN, empreinte, motDePasseOk } from "@/lib/admin";

export async function connexion(form: FormData) {
  const mdp = String(form.get("mdp") ?? "");
  if (!motDePasseOk(mdp)) redirect("/admin?refus=1");
  (await cookies()).set(COOKIE_ADMIN, empreinte(mdp), {
    httpOnly: true,
    secure: true,
    sameSite: "lax",
    path: "/admin",
    maxAge: 60 * 60 * 24 * 90,
  });
  redirect("/admin");
}

export async function deconnexion() {
  (await cookies()).delete({ name: COOKIE_ADMIN, path: "/admin" });
  redirect("/admin");
}
