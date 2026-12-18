import type { NextConfig } from "next";
const config: NextConfig = {
  serverExternalPackages: ["@react-pdf/renderer"],
  // Les polices du PDF sont lues sur le disque : on les embarque dans les fonctions concernées.
  outputFileTracingIncludes: {
    "/api/pdf/[sessionId]": ["./polices/**"],
    "/api/stripe-webhook": ["./polices/**"],
    "/api/generate": ["./polices/**"],
  },
};
export default config;
