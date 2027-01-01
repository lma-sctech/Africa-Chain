// Sentry n'est chargé que si un DSN est configuré. Sans DSN (cas du
// développement local), le SDK et OpenTelemetry ne sont ni compilés au
// démarrage ni envoyés au navigateur : `NEXT_PUBLIC_SENTRY_DSN` est remplacé
// par sa valeur à la compilation, et la branche morte disparaît.
export const sentryDsn = process.env.NEXT_PUBLIC_SENTRY_DSN ?? "";

export const isSentryEnabled = sentryDsn !== "";

export const sentryDataCollection = {
  userInfo: false,
  cookies: false,
  httpHeaders: false,
  httpBodies: [],
  urlQueryParams: false,
  genAI: { inputs: false, outputs: false },
  databaseQueryData: false,
  graphQL: { document: false, variables: false },
  stackFrameVariables: false,
  frameContextLines: 0,
};

export function loadSentry(): Promise<typeof import("@sentry/nextjs")> | null {
  return isSentryEnabled ? import("@sentry/nextjs") : null;
}
