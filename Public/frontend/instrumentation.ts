import type { Instrumentation } from "next";
import { isSentryEnabled, loadSentry } from "@/lib/sentry";

export async function register() {
  if (isSentryEnabled && process.env.NEXT_RUNTIME === "nodejs") {
    await import("./sentry.server.config");
  }
}

export const onRequestError: Instrumentation.onRequestError = async (...args) => {
  const sentry = await loadSentry();
  sentry?.captureRequestError(...args);
};
