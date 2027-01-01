import * as Sentry from "@sentry/nextjs";
import { sentryDataCollection } from "@/lib/sentry";

Sentry.init({
  dsn: process.env.NEXT_PUBLIC_SENTRY_DSN,
  tracesSampleRate: 0.1,
  dataCollection: sentryDataCollection,
  enabled: Boolean(process.env.NEXT_PUBLIC_SENTRY_DSN),
});
