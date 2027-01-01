import {
  loadSentry,
  sentryDataCollection,
  sentryDsn,
} from "@/lib/sentry";

let sentry: typeof import("@sentry/nextjs") | undefined;

void loadSentry()?.then((sdk) => {
  sdk.init({
    dsn: sentryDsn,
    tracesSampleRate: 0.1,
    dataCollection: sentryDataCollection,
  });
  sentry = sdk;
});

export function onRouterTransitionStart(href: string, navigationType: string) {
  sentry?.captureRouterTransitionStart(href, navigationType);
}
