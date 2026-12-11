import createClient from "openapi-fetch";
import type { paths } from "./schema";

/**
 * Client typé de l'API DRF du backend, généré depuis `openapi.yml`
 * (`npm run api:generate`). Usage côté serveur uniquement : l'URL interne
 * `backend:8000` n'est pas joignable depuis le navigateur.
 *
 * L'API de contenu Wagtail (`/api/v2/`) est exclue du schéma DRF :
 * elle passe par `lib/wagtail.ts`.
 */
export const apiClient = createClient<paths>({
  baseUrl: process.env.INTERNAL_API_URL ?? "http://backend:8000",
});
