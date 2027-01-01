"use client";

import { useEffect } from "react";
import { siteConfig } from "@/config/site";
import { loadSentry } from "@/lib/sentry";

// Exception assumée à la règle « aucun texte en dur » : cette page remplace la
// racine de l'application quand le layout lui-même échoue. Elle s'exécute donc
// hors du fournisseur next-intl, sans accès aux messages ; elle reste en français.
export default function GlobalError({
  error,
  reset,
}: {
  error: Error & { digest?: string };
  reset: () => void;
}) {
  useEffect(() => {
    void loadSentry()?.then((sentry) => sentry.captureException(error));
  }, [error]);

  return (
    <html lang="fr">
      <body>
        <main>
          <p>{siteConfig.name}</p>
          <h1>Une erreur est survenue.</h1>
          <button onClick={() => reset()} type="button">
            Réessayer
          </button>
        </main>
      </body>
    </html>
  );
}
