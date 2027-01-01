import { getTranslations, setRequestLocale } from "next-intl/server";
import { DirectoryListPage } from "@/components/directory-list-page";
import type {
  DirectoryCollection,
  DirectoryCountry,
  DirectoryTaxonomy,
} from "@/lib/directory";
import {
  loadDirectoryCollection,
  loadDirectoryFilters,
} from "@/lib/directory";

export const dynamic = "force-dynamic";

function getFirstValue(value: string | string[] | undefined): string {
  return Array.isArray(value) ? (value[0] ?? "") : (value ?? "");
}

function getPageNumber(value: string | string[] | undefined): number {
  const page = Number(getFirstValue(value));
  return Number.isSafeInteger(page) && page > 0 ? page : 1;
}

export default async function DirectoryPage({
  params,
  searchParams,
}: {
  params: Promise<{ locale: string }>;
  searchParams: Promise<{
    q?: string | string[];
    country?: string | string[];
    taxonomy?: string | string[];
    term?: string | string[];
    page?: string | string[];
  }>;
}) {
  const [{ locale }, queryParams] = await Promise.all([params, searchParams]);
  setRequestLocale(locale);

  const query = getFirstValue(queryParams.q).trim();
  const country = getFirstValue(queryParams.country);
  const taxonomy = getFirstValue(queryParams.taxonomy);
  const term = getFirstValue(queryParams.term);
  const page = getPageNumber(queryParams.page);
  const t = await getTranslations("directory");

  let collection: DirectoryCollection | null = null;
  let countries: DirectoryCountry[] = [];
  let taxonomies: DirectoryTaxonomy[] = [];
  try {
    [collection, { countries, taxonomies }] = await Promise.all([
      loadDirectoryCollection({ query, country, taxonomy, term, page, pageSize: 12 }),
      loadDirectoryFilters(),
    ]);
  } catch (error) {
    console.error("Impossible de charger l’annuaire.", error);
  }

  const totalPages = collection
    ? Math.max(1, Math.ceil(collection.totalCount / collection.pageSize))
    : 1;

  return (
    <DirectoryListPage
      collection={collection}
      countries={countries}
      labels={{
        home: t("home"),
        title: t("title"),
        intro: t("intro"),
        searchLabel: t("searchLabel"),
        searchPlaceholder: t("searchPlaceholder"),
        country: t("country"),
        allCountries: t("allCountries"),
        taxonomy: t("taxonomy"),
        allTaxonomies: t("allTaxonomies"),
        term: t("term"),
        allTerms: t("allTerms"),
        applyFilters: t("applyFilters"),
        empty: t("empty"),
        noResults: t("noResults"),
        loadError: t("loadError"),
        resultCount: t("resultCount", { count: collection?.totalCount ?? 0 }),
        pagination: t("pagination"),
        previous: t("previous"),
        next: t("next"),
        pageStatus: t("pageStatus", {
          page: collection?.page ?? page,
          total: totalPages,
        }),
        viewListing: t("viewListing"),
        verified: t("verified"),
      }}
      locale={locale}
      query={query}
      country={country}
      taxonomy={taxonomy}
      taxonomies={taxonomies}
      term={term}
    />
  );
}
