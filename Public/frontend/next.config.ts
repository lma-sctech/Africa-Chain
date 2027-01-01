import createNextIntlPlugin from "next-intl/plugin";
import { withSentryConfig } from "@sentry/nextjs/config";
import type { NextConfig } from "next";

const withNextIntl = createNextIntlPlugin("./i18n/request.ts");

const nextConfig: NextConfig = {
  output: "standalone",
  ...(process.env.NODE_ENV === "development" ? { allowedDevOrigins: ["frontend"] } : {}),
};

// Le plugin Sentry (instrumentation du build, envoi des sourcemaps) ne sert
// qu'aux builds de production, ou quand un DSN est configuré. En développement
// local sans DSN, il ralentit chaque compilation pour rien.
const useSentryPlugin =
  process.env.NODE_ENV === "production" || Boolean(process.env.NEXT_PUBLIC_SENTRY_DSN);

export default useSentryPlugin
  ? withSentryConfig(withNextIntl(nextConfig), {
      silent: true,
      sourcemaps: { disable: !process.env.SENTRY_AUTH_TOKEN },
    })
  : withNextIntl(nextConfig);
