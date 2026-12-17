import { notFound } from "next/navigation";
import { getTranslations, setRequestLocale } from "next-intl/server";
import { ContentPage } from "@/components/content-page";
import { ContentListPage } from "@/components/content-list-page";
import {
  getContentSectionFromSlug,
  type ContentSectionKey,
} from "@/lib/content-sections";
import {
  loadContentCollection,
  loadContentThemeOptions,
  type ContentTaxonOption,
  getContentPageBySlug,
  type WagtailContentPage,
} from "@/lib/wagtail";

export const dynamic = "force-dynamic";

const sectionTitleKeys: Record<
  ContentSectionKey,
  "news" | "regulations" | "resources" | "glossary" | "agenda"
> = {
  news: "news",
  regulations: "regulations",
  resources: "resources",
  glossary: "glossary",
  events: "agenda",
};

export default async function WagtailPageRoute({
  params,
  searchParams,
}: {
  params: Promise<{ locale: string; slug: string }>;
  searchParams: Promise<{ page?: string | string[]; q?: string | string[]; theme?: string | string[] }>;
}) {
  const { locale, slug } = await params;
  setRequestLocale(locale);

  const section = getContentSectionFromSlug(slug, locale);
  if (section) {
    const [{ page: rawPage, q: rawQuery, theme: rawTheme }, homeT, listT, commonT, siteT] = await Promise.all([
      searchParams,
      getTranslations("home"),
      getTranslations("contentList"),
      getTranslations("common"),
      getTranslations("site"),
    ]);
    const pageValue = Array.isArray(rawPage) ? rawPage[0] : rawPage;
    const requestedPage = Number(pageValue);
    const queryValue = Array.isArray(rawQuery) ? rawQuery[0] : rawQuery;
    const query = queryValue?.trim() ?? "";
    const themeValue = Array.isArray(rawTheme) ? rawTheme[0] : rawTheme;
    const theme = themeValue?.trim() ?? "";
    const pageNumber =
      Number.isSafeInteger(requestedPage) && requestedPage > 0
        ? requestedPage
        : 1;
    let collection = null;
    try {
      collection = await loadContentCollection(section, locale, pageNumber, 12, query, theme);
    } catch (error) {
      console.error(`Impossible de charger la rubrique CMS « ${section} ».`, error);
    }
    let themes: ContentTaxonOption[] = [];
    try {
      themes = await loadContentThemeOptions(locale);
    } catch (error) {
      console.error("Impossible de charger les thèmes CMS.", error);
    }

    const totalPages = collection
      ? Math.ceil(collection.totalCount / collection.pageSize)
      : 0;
    return (
      <ContentListPage
        collection={collection}
        labels={{
          home: siteT("home"),
          intro: listT("intro"),
          empty: listT("empty"),
          noResults: listT("noResults"),
          loadError: listT("loadError"),
          searchLabel: listT("searchLabel"),
          searchPlaceholder: listT("searchPlaceholder"),
          searchButton: listT("searchButton"),
          themeLabel: listT("themeLabel"),
          allThemes: listT("allThemes"),
          imageUnavailable: listT("imageUnavailable"),
          imageCredit: listT("imageCredit"),
          source: homeT("source"),
          location: homeT("location"),
          resourceTypes: {
            guide: homeT("resourceTypes.guide"),
            template: homeT("resourceTypes.template"),
            report: homeT("resourceTypes.report"),
          },
          previous: commonT("pagination.previous"),
          next: commonT("pagination.next"),
          paginationLabel: commonT("pagination.nav"),
          pageStatus: commonT("pagination.status", {
            page: collection?.page ?? 1,
            total: totalPages,
          }),
        }}
        locale={locale}
        query={query}
        theme={theme}
        themes={themes}
        section={section}
        title={homeT(sectionTitleKeys[section])}
      />
    );
  }

  let page: WagtailContentPage | null = null;
  let loadError = false;
  try {
    page = await getContentPageBySlug(slug, locale);
  } catch (error) {
    console.error(`Impossible de charger la page CMS « ${slug} ».`, error);
    loadError = true;
  }
  const [contentT, siteT] = await Promise.all([
    getTranslations("content"),
    getTranslations("site"),
  ]);
  if (loadError) {
    return (
      <main className="mx-auto min-h-screen max-w-wrap px-gutter py-12" id="contenu">
        <p className="rounded-card border border-orange/30 bg-white p-5" role="alert">
          {contentT("loadError")}
        </p>
      </main>
    );
  }
  if (!page) {
    notFound();
  }

  return (
    <ContentPage
      labels={{
        home: siteT("home"),
        standard: contentT("standard"),
        regulation: contentT("regulation"),
        resource: contentT("resource"),
        glossary: contentT("glossary"),
        event: contentT("event"),
        news: contentT("news"),
        source: contentT("source"),
        date: contentT("date"),
        openSource: contentT("openSource"),
        resourceLink: contentT("resourceLink"),
        registrationLink: contentT("registrationLink"),
        location: contentT("location"),
        imageUnavailable: contentT("imageUnavailable"),
        imageCredit: contentT("imageCredit"),
      }}
      locale={locale}
      page={page}
    />
  );
}
