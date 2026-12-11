import Link from "next/link";
import { getTranslations, setRequestLocale } from "next-intl/server";
import { siteConfig } from "@/config/site";
import { getDirectoryLabel, type DirectoryListing } from "@/lib/directory";
import { searchSite } from "@/lib/search";
import type { WagtailContentPage } from "@/lib/wagtail";

export const dynamic = "force-dynamic";

function getTypeKey(type: string): "standard" | "regulation" | "resource" | "glossary" | "event" {
  switch (type) {
    case "cms.RegulationPage":
      return "regulation";
    case "cms.ResourcePage":
      return "resource";
    case "cms.GlossaryPage":
      return "glossary";
    case "cms.EventPage":
      return "event";
    default:
      return "standard";
  }
}

function SearchResults({
  items,
  locale,
  typeLabel,
}: {
  items: WagtailContentPage[];
  locale: string;
  typeLabel: (type: string) => string;
}) {
  return (
    <ul className="grid gap-4">
      {items.map((item) => (
        <li key={item.id}>
          <article className="rounded-card border border-line bg-white p-5 shadow-card">
            <p className="mb-2 text-xs font-bold uppercase tracking-wide text-orange">
              {typeLabel(item.meta.type)}
            </p>
            <h2 className="text-xl font-bold text-navy-900">
              <Link className="hover:text-blue" href={`/${locale}/${item.meta.slug}`}>
                {item.title}
              </Link>
            </h2>
            {item.intro ? <p className="mt-2 text-muted">{item.intro}</p> : null}
          </article>
        </li>
      ))}
    </ul>
  );
}

function OrganizationSearchResults({
  items,
  locale,
  verifiedLabel,
}: {
  items: DirectoryListing[];
  locale: string;
  verifiedLabel: string;
}) {
  return (
    <ul className="grid gap-4">
      {items.map((item) => (
        <li key={item.slug}>
          <article className="rounded-card border border-line bg-white p-5 shadow-card">
            {item.is_verified ? (
              <p className="mb-2 text-xs font-bold uppercase tracking-wide text-blue">
                {verifiedLabel}
              </p>
            ) : null}
            <h2 className="text-xl font-bold text-navy-900">
              <Link
                className="hover:text-blue"
                href={`/${locale}/annuaire/${encodeURIComponent(item.slug)}`}
              >
                {item.display_name || item.legal_name}
              </Link>
            </h2>
            <p className="mt-2 text-muted">
              {[item.city, getDirectoryLabel(item.country, locale)]
                .filter(Boolean)
                .join(", ")}
            </p>
          </article>
        </li>
      ))}
    </ul>
  );
}

export default async function SearchPage({
  params,
  searchParams,
}: {
  params: Promise<{ locale: string }>;
  searchParams: Promise<{ q?: string | string[] }>;
}) {
  const [{ locale }, queryParams] = await Promise.all([params, searchParams]);
  setRequestLocale(locale);

  const rawQuery = Array.isArray(queryParams.q) ? queryParams.q[0] : queryParams.q;
  const query = rawQuery?.trim() ?? "";
  const [t, contentT, directoryT] = await Promise.all([
    getTranslations("search"),
    getTranslations("content"),
    getTranslations("directory"),
  ]);
  let contentResults: WagtailContentPage[] = [];
  let organizationResults: DirectoryListing[] = [];
  let loadError = false;

  if (query) {
    try {
      const results = await searchSite(query, locale);
      contentResults = results.content;
      organizationResults = results.organizations;
    } catch (error) {
      console.error("Impossible d’effectuer la recherche.", error);
      loadError = true;
    }
  }
  const hasResults = contentResults.length > 0 || organizationResults.length > 0;

  return (
    <main className="mx-auto min-h-screen max-w-wrap px-gutter py-10 md:py-14" id="contenu">
      <Link
        className="mb-6 inline-flex min-h-11 items-center font-semibold text-blue hover:underline"
        href={`/${locale}`}
      >
        {siteConfig.name}
      </Link>
      <section aria-labelledby="search-title" className="grid gap-6">
        <div>
          <h1 className="text-3xl font-bold text-navy-900 md:text-4xl" id="search-title">
            {t("title")}
          </h1>
          <p className="mt-2 text-muted">{t("description")}</p>
        </div>
        <form
          action={`/${locale}/recherche`}
          className="flex flex-col gap-3 rounded-card border border-line bg-white p-4 shadow-card sm:flex-row"
          role="search"
        >
          <label className="sr-only" htmlFor="search-query">
            {t("fieldLabel")}
          </label>
          <input
            className="min-h-12 min-w-0 flex-1 rounded-lg border border-line px-4"
            defaultValue={query}
            id="search-query"
            name="q"
            placeholder={t("placeholder")}
            type="search"
          />
          <button className="btn-primary min-h-12 rounded-lg px-6 font-semibold" type="submit">
            {t("button")}
          </button>
        </form>

        {!query ? <p className="text-muted">{t("noQuery")}</p> : null}
        {loadError ? (
          <p className="rounded-card border border-orange/30 bg-white p-5" role="alert">
            {t("loadError")}
          </p>
        ) : null}
        {query && !loadError && !hasResults ? (
          <p className="rounded-card border border-dashed border-line bg-white p-5 text-muted">
            {t("noResults")}
          </p>
        ) : null}
        {contentResults.length > 0 ? (
          <div className="grid gap-4">
            <h2 className="text-2xl font-bold text-navy-900">{t("contentResults")}</h2>
            <SearchResults
              items={contentResults}
              locale={locale}
              typeLabel={(type) => contentT(getTypeKey(type))}
            />
          </div>
        ) : null}
        {organizationResults.length > 0 ? (
          <div className="grid gap-4">
            <h2 className="text-2xl font-bold text-navy-900">
              {t("organizationResults")}
            </h2>
            <OrganizationSearchResults
              items={organizationResults}
              locale={locale}
              verifiedLabel={directoryT("verified")}
            />
          </div>
        ) : null}
      </section>
    </main>
  );
}
