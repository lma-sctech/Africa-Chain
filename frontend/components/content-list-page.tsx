import Link from "next/link";
import { CmsImage } from "@/components/cms-image";
import type {
  PaginatedContentCollection,
  WagtailContentPage,
} from "@/lib/wagtail";
import type { ContentSectionKey } from "@/lib/content-sections";
import { getContentSectionSlug } from "@/lib/content-sections";

type ContentListLabels = {
  home: string;
  intro: string;
  empty: string;
  noResults: string;
  loadError: string;
  searchLabel: string;
  searchPlaceholder: string;
  searchButton: string;
  themeLabel: string;
  allThemes: string;
  imageUnavailable: string;
  imageCredit: string;
  source: string;
  location: string;
  resourceTypes: {
    guide: string;
    template: string;
    report: string;
  };
  previous: string;
  next: string;
  paginationLabel: string;
  pageStatus: string;
};

function getPageDate(page: WagtailContentPage): string | null {
  if (page.issue_date) {
    return page.issue_date;
  }
  if (page.starts_at) {
    return page.starts_at;
  }
  return page.meta.type === "cms.StandardPage" || page.meta.type === "cms.NewsPage"
    ? page.meta.first_published_at ?? null
    : null;
}

function getResourceTypeLabel(
  type: string | undefined,
  labels: ContentListLabels["resourceTypes"],
): string | null {
  if (type === "guide") {
    return labels.guide;
  }
  if (type === "template") {
    return labels.template;
  }
  if (type === "report") {
    return labels.report;
  }
  return null;
}

function ContentCard({
  page,
  locale,
  labels,
}: {
  page: WagtailContentPage;
  locale: string;
  labels: ContentListLabels;
}) {
  const date = getPageDate(page);
  const formattedDate =
    date && !Number.isNaN(Date.parse(date))
      ? new Intl.DateTimeFormat(locale, { dateStyle: "medium" }).format(
          new Date(date),
        )
      : null;
  const resourceType = getResourceTypeLabel(page.resource_type, labels.resourceTypes);

  return (
    <article className="flex h-full flex-col rounded-card border border-line bg-white p-5 shadow-card">
      <CmsImage
        alt={page.cover_image_alt}
        credit={page.cover_image_credit}
        creditLabel={labels.imageCredit}
        imageClassName="mb-4 aspect-video w-full rounded-lg object-cover"
        rendition={page.cover_image_rendition}
        unavailableLabel={labels.imageUnavailable}
      />
      {resourceType ? (
        <p className="mb-3 text-xs font-bold uppercase tracking-wide text-orange">
          {resourceType}
        </p>
      ) : null}
      <h2 className="text-xl font-bold leading-snug text-navy-900">
        <Link className="hover:text-blue" href={`/${locale}/${page.meta.slug}`}>
          {page.title}
        </Link>
      </h2>
      {page.intro ? (
        <p className="mt-2 text-sm leading-6 text-muted">{page.intro}</p>
      ) : page.definition ? (
        <p className="mt-2 text-sm leading-6 text-muted">{page.definition}</p>
      ) : null}
      <div className="mt-auto flex flex-wrap gap-x-4 gap-y-2 pt-4 text-xs text-muted">
        {page.source_name ? (
          <span>
            <span className="sr-only">{labels.source}: </span>
            {page.source_name}
          </span>
        ) : null}
        {page.location ? (
          <span>
            <span className="sr-only">{labels.location}: </span>
            {page.location}
          </span>
        ) : null}
        {formattedDate ? <time dateTime={date ?? undefined}>{formattedDate}</time> : null}
      </div>
    </article>
  );
}

export function ContentListPage({
  collection,
  labels,
  locale,
  section,
  title,
  query,
  theme = "",
  themes = [],
}: {
  collection: PaginatedContentCollection | null;
  labels: ContentListLabels;
  locale: string;
  section: ContentSectionKey;
  title: string;
  query: string;
  theme?: string;
  themes?: Array<{ slug: string; label: string }>;
}) {
  const sectionPath = `/${locale}/${getContentSectionSlug(section, locale)}`;
  const pageCount = collection
    ? Math.ceil(collection.totalCount / collection.pageSize)
    : 0;
  const currentPage = collection?.page ?? 1;
  function getPageHref(page: number) {
    const params = new URLSearchParams();
    if (query) {
      params.set("q", query);
    }
    if (theme) params.set("theme", theme);
    params.set("page", String(page));
    return `${sectionPath}?${params.toString()}`;
  }

  return (
    <main className="mx-auto min-h-screen max-w-wrap px-gutter py-10 md:py-14" id="contenu">
      <Link
        className="mb-6 inline-flex min-h-11 items-center font-semibold text-blue hover:underline"
        href={`/${locale}`}
      >
        {labels.home}
      </Link>
      <section aria-labelledby="content-list-title" className="grid gap-6">
        <header>
          <h1
            className="text-3xl font-bold text-navy-900 md:text-4xl"
            id="content-list-title"
          >
            {title}
          </h1>
          <p className="mt-2 max-w-prose text-muted">{labels.intro}</p>
        </header>

        <form
          action={sectionPath}
          className="grid gap-3 rounded-card border border-line bg-white p-4 shadow-card sm:grid-cols-[minmax(0,1fr)_minmax(12rem,auto)_auto]"
          role="search"
        >
          <label className="sr-only" htmlFor="content-list-query">
            {labels.searchLabel}
          </label>
          <input
            className="min-h-12 min-w-0 flex-1 rounded-lg border border-line px-4"
            defaultValue={query}
            id="content-list-query"
            name="q"
            placeholder={labels.searchPlaceholder}
            type="search"
          />
          {themes.length > 0 ? (
            <div className="grid gap-1">
              <label className="sr-only" htmlFor="content-list-theme">{labels.themeLabel}</label>
              <select
                className="min-h-12 rounded-lg border border-line bg-white px-3"
                defaultValue={theme}
                id="content-list-theme"
                name="theme"
              >
                <option value="">{labels.allThemes}</option>
                {themes.map((item) => <option key={item.slug} value={item.slug}>{item.label}</option>)}
              </select>
            </div>
          ) : null}
          <button
            className="btn-primary min-h-12 rounded-lg px-6 font-semibold"
            type="submit"
          >
            {labels.searchButton}
          </button>
        </form>

        {!collection ? (
          <p className="rounded-card border border-orange/30 bg-white p-5" role="alert">
            {labels.loadError}
          </p>
        ) : collection.items.length === 0 ? (
          <p className="rounded-card border border-dashed border-line bg-white p-5 text-muted">
            {query || theme ? labels.noResults : labels.empty}
          </p>
        ) : (
          <ul className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {collection.items.map((page) => (
              <li key={page.id}>
                <ContentCard labels={labels} locale={locale} page={page} />
              </li>
            ))}
          </ul>
        )}

        {collection && pageCount > 1 ? (
          <nav
            aria-label={labels.paginationLabel}
            className="flex flex-wrap items-center justify-between gap-3 border-t border-line pt-5"
          >
            {currentPage > 1 ? (
              <Link
                className="inline-flex min-h-11 items-center rounded-lg border border-line px-4 font-semibold text-navy-900 hover:bg-blue-soft"
                href={getPageHref(currentPage - 1)}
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
                href={getPageHref(currentPage + 1)}
                rel="next"
              >
                {labels.next}
              </Link>
            ) : (
              <span />
            )}
          </nav>
        ) : null}
      </section>
    </main>
  );
}
