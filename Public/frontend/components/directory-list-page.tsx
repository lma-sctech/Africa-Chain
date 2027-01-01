import Link from "next/link";
import type {
  DirectoryCollection,
  DirectoryCountry,
  DirectoryTaxonomy,
} from "@/lib/directory";
import { getDirectoryLabel } from "@/lib/directory";

type DirectoryLabels = {
  home: string;
  title: string;
  intro: string;
  searchLabel: string;
  searchPlaceholder: string;
  country: string;
  allCountries: string;
  taxonomy: string;
  allTaxonomies: string;
  term: string;
  allTerms: string;
  applyFilters: string;
  empty: string;
  noResults: string;
  loadError: string;
  resultCount: string;
  pagination: string;
  previous: string;
  next: string;
  pageStatus: string;
  viewListing: string;
  verified: string;
};

function getPageHref(
  locale: string,
  page: number,
  filters: { query: string; country: string; taxonomy: string; term: string },
) {
  const params = new URLSearchParams();
  for (const [key, value] of Object.entries(filters)) {
    if (value) params.set(key === "query" ? "q" : key, value);
  }
  params.set("page", String(page));
  return `/${locale}/annuaire?${params.toString()}`;
}

export function DirectoryListPage({
  locale,
  collection,
  countries,
  taxonomies,
  query,
  country,
  taxonomy,
  term,
  labels,
}: {
  locale: string;
  collection: DirectoryCollection | null;
  countries: DirectoryCountry[];
  taxonomies: DirectoryTaxonomy[];
  query: string;
  country: string;
  taxonomy: string;
  term: string;
  labels: DirectoryLabels;
}) {
  const selectedTaxonomy = taxonomies.find((item) => item.slug === taxonomy);
  const pageCount = collection
    ? Math.ceil(collection.totalCount / collection.pageSize)
    : 0;
  const currentPage = collection?.page ?? 1;
  const filters = { query, country, taxonomy, term };

  return (
    <main className="mx-auto grid min-h-screen max-w-wrap content-start gap-8 px-gutter py-10 md:py-14" id="contenu">
      <Link
        className="inline-flex min-h-11 items-center font-semibold text-blue hover:underline"
        href={`/${locale}`}
      >
        {labels.home}
      </Link>
      <header>
        <h1 className="text-3xl font-bold text-navy-900 md:text-4xl">{labels.title}</h1>
        <p className="mt-2 max-w-prose text-muted">{labels.intro}</p>
      </header>

      <form
        action={`/${locale}/annuaire`}
        className="grid gap-4 rounded-card border border-line bg-white p-5 shadow-card md:grid-cols-2 lg:grid-cols-4"
        role="search"
      >
        <div className="grid gap-2 lg:col-span-2">
          <label className="font-semibold text-navy-900" htmlFor="directory-query">
            {labels.searchLabel}
          </label>
          <input
            className="min-h-12 rounded-lg border border-line px-4"
            defaultValue={query}
            id="directory-query"
            name="q"
            placeholder={labels.searchPlaceholder}
            type="search"
          />
        </div>
        <div className="grid gap-2">
          <label className="font-semibold text-navy-900" htmlFor="directory-country">
            {labels.country}
          </label>
          <select
            className="min-h-12 rounded-lg border border-line bg-white px-3"
            defaultValue={country}
            id="directory-country"
            name="country"
          >
            <option value="">{labels.allCountries}</option>
            {countries.map((item) => (
              <option key={item.code} value={item.code}>
                {getDirectoryLabel(item, locale)}
              </option>
            ))}
          </select>
        </div>
        <div className="grid gap-2">
          <label className="font-semibold text-navy-900" htmlFor="directory-taxonomy">
            {labels.taxonomy}
          </label>
          <select
            className="min-h-12 rounded-lg border border-line bg-white px-3"
            defaultValue={taxonomy}
            id="directory-taxonomy"
            name="taxonomy"
          >
            <option value="">{labels.allTaxonomies}</option>
            {taxonomies.map((item) => (
              <option key={item.slug} value={item.slug}>
                {getDirectoryLabel(item, locale)}
              </option>
            ))}
          </select>
        </div>
        {selectedTaxonomy ? (
          <div className="grid gap-2">
            <label className="font-semibold text-navy-900" htmlFor="directory-term">
              {labels.term}
            </label>
            <select
              className="min-h-12 rounded-lg border border-line bg-white px-3"
              defaultValue={term}
              id="directory-term"
              name="term"
            >
              <option value="">{labels.allTerms}</option>
              {selectedTaxonomy.terms.map((item) => (
                <option key={item.slug} value={item.slug}>
                  {getDirectoryLabel(item, locale)}
                </option>
              ))}
            </select>
          </div>
        ) : null}
        <div className="flex items-end">
          <button
            className="btn-primary min-h-12 w-full rounded-lg px-5 font-semibold"
            type="submit"
          >
            {labels.applyFilters}
          </button>
        </div>
      </form>

      {!collection ? (
        <p className="rounded-card border border-orange/30 bg-white p-5" role="alert">
          {labels.loadError}
        </p>
      ) : collection.items.length === 0 ? (
        <p className="rounded-card border border-dashed border-line bg-white p-5 text-muted">
          {query || country || taxonomy || term ? labels.noResults : labels.empty}
        </p>
      ) : (
        <>
          <p aria-live="polite" className="text-sm text-muted">
            {labels.resultCount}
          </p>
          <ul className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {collection.items.map((listing) => (
              <li key={listing.slug}>
                <article className="flex h-full flex-col rounded-card border border-line bg-white p-5 shadow-card">
                  {listing.is_verified ? (
                    <p className="mb-2 text-xs font-bold uppercase tracking-wide text-blue">
                      {labels.verified}
                    </p>
                  ) : null}
                  <h2 className="text-xl font-bold text-navy-900">
                    <Link
                      className="hover:text-blue"
                      href={`/${locale}/annuaire/${encodeURIComponent(listing.slug)}`}
                    >
                      {listing.display_name || listing.legal_name}
                    </Link>
                  </h2>
                  <p className="mt-1 text-sm text-muted">
                    {[listing.city, getDirectoryLabel(listing.country, locale)]
                      .filter(Boolean)
                      .join(", ")}
                  </p>
                  {listing.public_description ? (
                    <p className="mt-3 text-sm leading-6 text-muted">
                      {listing.public_description}
                    </p>
                  ) : null}
                  {listing.taxons.length > 0 ? (
                    <ul aria-label={labels.taxonomy} className="mt-4 flex flex-wrap gap-2">
                      {listing.taxons.map((item) => (
                        <li
                          className="rounded-full bg-blue-soft px-3 py-1 text-xs font-semibold text-navy-900"
                          key={item.slug}
                        >
                          {getDirectoryLabel(item, locale)}
                        </li>
                      ))}
                    </ul>
                  ) : null}
                  <Link
                    className="mt-auto inline-flex min-h-11 items-end pt-4 font-semibold text-blue hover:underline"
                    href={`/${locale}/annuaire/${encodeURIComponent(listing.slug)}`}
                  >
                    {labels.viewListing}
                  </Link>
                </article>
              </li>
            ))}
          </ul>
        </>
      )}

      {collection && pageCount > 1 ? (
        <nav
          aria-label={labels.pagination}
          className="flex flex-wrap items-center justify-between gap-3 border-t border-line pt-5"
        >
          {currentPage > 1 ? (
            <Link
              className="inline-flex min-h-11 items-center rounded-lg border border-line px-4 font-semibold text-navy-900 hover:bg-blue-soft"
              href={getPageHref(locale, currentPage - 1, filters)}
              rel="prev"
            >
              {labels.previous}
            </Link>
          ) : (
            <span />
          )}
          <span aria-live="polite" className="text-sm text-muted">
            {labels.pageStatus}
          </span>
          {currentPage < pageCount ? (
            <Link
              className="inline-flex min-h-11 items-center rounded-lg border border-line px-4 font-semibold text-navy-900 hover:bg-blue-soft"
              href={getPageHref(locale, currentPage + 1, filters)}
              rel="next"
            >
              {labels.next}
            </Link>
          ) : (
            <span />
          )}
        </nav>
      ) : null}
    </main>
  );
}
