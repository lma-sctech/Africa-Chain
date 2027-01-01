import type { Metadata } from "next";
import { hasLocale, NextIntlClientProvider } from "next-intl";
import { getMessages, getTranslations, setRequestLocale } from "next-intl/server";
import { notFound } from "next/navigation";
import { SiteHeader } from "@/components/site-header";
import { SiteFooter } from "@/components/site-footer";
import { siteConfig } from "@/config/site";
import { routing } from "@/i18n/routing";
import { getTextDirection } from "@/lib/i18n";
import { getContentSectionSlug } from "@/lib/content-sections";
import "../globals.css";

export async function generateMetadata({
  params,
}: {
  params: Promise<{ locale: string }>;
}): Promise<Metadata> {
  const { locale } = await params;
  const t = await getTranslations({ locale, namespace: "site" });
  return {
    title: siteConfig.name,
    description: t("description"),
    referrer: "no-referrer",
  };
}

export function generateStaticParams() {
  return routing.locales.map((locale) => ({ locale }));
}

export default async function LocaleLayout({
  children,
  params,
}: Readonly<{
  children: React.ReactNode;
  params: Promise<{ locale: string }>;
}>) {
  const { locale } = await params;
  if (!hasLocale(routing.locales, locale)) notFound();

  setRequestLocale(locale);
  const messages = await getMessages();
  const t = await getTranslations();
  const navigation = [
    {
      href: `/${locale}/${getContentSectionSlug("news", locale)}`,
      label: t("home.news"),
    },
    {
      href: `/${locale}/${getContentSectionSlug("regulations", locale)}`,
      label: t("home.regulations"),
    },
    {
      href: `/${locale}/${getContentSectionSlug("resources", locale)}`,
      label: t("home.resources"),
    },
    {
      href: `/${locale}/${getContentSectionSlug("glossary", locale)}`,
      label: t("home.glossary"),
    },
    {
      href: `/${locale}/${getContentSectionSlug("events", locale)}`,
      label: t("home.agenda"),
    },
    { href: `/${locale}/annuaire`, label: t("home.directory") },
  ];
  if (process.env.PUBLIC_ACCOUNTS_ENABLED === "true") {
    navigation.push({ href: `/${locale}/compte/connexion`, label: t("account.label") });
  }

  return (
    <html lang={locale} dir={getTextDirection(locale)}>
      <body>
        <a className="skip-link" href="#contenu">
          {t("common.skipToContent")}
        </a>
        <SiteHeader
          homeLabel={t("site.home")}
          languageLabel={t("home.language")}
          locale={locale}
          menuLabel={t("site.menu")}
          navigation={navigation}
          navigationLabel={t("site.navigation")}
          tagline={t("site.tagline")}
        />
        <NextIntlClientProvider messages={messages}>{children}</NextIntlClientProvider>
        <SiteFooter
          locale={locale}
          navigation={navigation}
          navigationLabel={t("site.footerNavigation")}
          tagline={t("site.tagline")}
        />
      </body>
    </html>
  );
}
