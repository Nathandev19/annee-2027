import Stripe from "stripe";
import { createClient } from "@supabase/supabase-js";
import { Resend } from "resend";

function env(nom: string): string {
  const v = process.env[nom];
  if (!v) throw new Error(`Variable d'environnement manquante : ${nom}`);
  return v;
}

export const stripe = () => new Stripe(env("STRIPE_SECRET_KEY"));
export const db = () =>
  createClient(env("SUPABASE_URL"), env("SUPABASE_SERVICE_ROLE_KEY"), {
    auth: { persistSession: false },
  });
export const resend = () => new Resend(env("RESEND_API_KEY"));
export const EXPEDITEUR = () => env("EMAIL_EXPEDITEUR"); // ex. "Ton année 2027 <bonjour@tondomaine.fr>"
