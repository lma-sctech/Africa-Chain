import { getTranslations } from "next-intl/server";
import { HomePage } from "@/components/home-page";
import { loadHomeContent } from "@/lib/wagtail";

export const dynamic = "force-dynamic";

export default async function HomeRoute({
  params,
}: {
  params: Promise<{ locale: string }>;
}) {
  const { locale } = await params;
  const [t, content] = await Promise.all([
    getTranslations("home"),
    loadHomeContent(locale),
  ]);

  return (
    <HomePage
      content={content}
      labels={{
        eyebrow: t("eyebrow"),
        title: t("heroTitle"),
        description: t("heroDescription"),
        searchLabel: t("searchLabel"),
        searchPlaceholder: t("searchPlaceholder"),
        searchButton: t("searchButton"),
        quickAccess: t("quickAccess"),
        regulations: t("regulations"),
        resources: t("resources"),
        glossary: t("glossary"),
        agenda: t("agenda"),
        directory: t("directory"),
        viewDirectory: t("viewDirectory"),
        viewAll: t("viewAll"),
        regulationsEmpty: t("regulationsEmpty"),
        resourcesEmpty: t("resourcesEmpty"),
        glossaryEmpty: t("glossaryEmpty"),
        agendaEmpty: t("agendaEmpty"),
        directoryEmpty: t("directoryEmpty"),
        loadError: t("loadError"),
        source: t("source"),
        location: t("location"),
        resourceTypes: {
          guide: t("resourceTypes.guide"),
          template: t("resourceTypes.template"),
          report: t("resourceTypes.report"),
        },
      }}
      locale={locale}
    />
  );
}
