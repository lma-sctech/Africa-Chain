import Link from "next/link";
import {
  getContentSectionSlug,
  type ContentSectionKey,
} from "@/lib/content-sections";
import type {
  ContentCollection,
  HomeContent,
  WagtailContentPage,
} from "@/lib/wagtail";

type HomeLabels = {
  eyebrow: string;
  title: string;
  description: string;
  searchLabel: string;
  searchPlaceholder: string;
  searchButton: string;
  quickAccess: string;
  regulations: string;
  resources: string;
  glossary: string;
  agenda: string;
  directory: string;
  viewDirectory: string;
  viewAll: string;
  regulationsEmpty: string;
  resourcesEmpty: string;
  glossaryEmpty: string;
  agendaEmpty: string;
  directoryEmpty: string;
  loadError: string;
  source: string;
  location: string;
  resourceTypes: {
    guide: string;
    template: string;
    report: string;
  };
};

function getResourceTypeLabel(
  type: string | undefined,
  labels: HomeLabels["resourceTypes"],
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
  labels: HomeLabels;
}) {
  const date = page.issue_date ?? page.starts_at;
  const displayDate = date
    ? new Intl.DateTimeFormat(locale, { dateStyle: "medium" }).format(
        new Date(date),
      )
    : null;
  const resourceType = getResourceTypeLabel(page.resource_type, labels.resourceTypes);

  return (
    <article className="flex h-full flex-col rounded-card border border-line bg-white p-5 shadow-card">
      {resourceType ? (
        <p className="mb-3 text-xs font-bold uppercase tracking-wide text-orange">
          {resourceType}
        </p>
      ) : null}
      <h3 className="text-lg font-bold leading-snug text-navy-900">
        <Link className="hover:text-blue" href={`/${locale}/${page.meta.slug}`}>
          {page.title}
        </Link>
      </h3>
      {page.intro ? <p className="mt-2 text-sm leading-6 text-muted">{page.intro}</p> : null}
      {page.definition ? (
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
        {displayDate ? <time dateTime={date ?? undefined}>{displayDate}</time> : null}
      </div>
    </article>
  );
}

function ContentSection({
  id,
  title,
  empty,
  collection,
  locale,
  labels,
  section,
}: {
  id: string;
  section: ContentSectionKey;
  title: string;
  empty: string;
  collection: ContentCollection;
  locale: string;
  labels: HomeLabels;
}) {
  return (
    <section
      aria-labelledby={`${id}-title`}
      className="scroll-mt-24"
      id={id}
    >
      <div className="mb-5 flex flex-wrap items-end justify-between gap-3">
        <h2
          className="border-s-4 border-orange ps-3 text-2xl font-bold text-navy-900 md:text-3xl"
          id={`${id}-title`}
        >
          {title}
        </h2>
        <Link
          aria-label={`${labels.viewAll} ${title}`}
          className="min-h-11 font-semibold text-blue hover:underline"
          href={`/${locale}/${getContentSectionSlug(section, locale)}`}
        >
          {labels.viewAll}
        </Link>
      </div>
      {collection.status === "error" ? (
        <p
          className="rounded-card border border-orange/30 bg-white p-5 text-ink"
          role="alert"
        >
          {labels.loadError}
        </p>
      ) : collection.items.length === 0 ? (
        <p className="rounded-card border border-dashed border-line bg-white/70 p-5 text-muted">
          {empty}
        </p>
      ) : (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {collection.items.map((page) => (
            <ContentCard key={page.id} labels={labels} locale={locale} page={page} />
          ))}
        </div>
      )}
    </section>
  );
}

export function HomePage({
  locale,
  content,
  labels,
}: {
  locale: string;
  content: HomeContent;
  labels: HomeLabels;
}) {
  const quickLinks = [
    { href: "#reglementation", label: labels.regulations },
    { href: "#ressources", label: labels.resources },
    { href: "#glossaire", label: labels.glossary },
    { href: "#agenda", label: labels.agenda },
    { href: "#annuaire", label: labels.directory },
  ];

  return (
    <main className="pb-16" id="contenu">
      <section className="bg-gradient-to-br from-navy-900 via-navy-800 to-[#143766] text-white">
        <div className="mx-auto grid max-w-wrap gap-10 px-gutter py-14 md:py-20 lg:grid-cols-[1.4fr_0.6fr] lg:items-center">
          <div>
            <p className="mb-4 text-sm font-bold uppercase tracking-[0.16em] text-orange-title">
              {labels.eyebrow}
            </p>
            <h1 className="max-w-3xl text-4xl font-extrabold leading-tight md:text-6xl">
              {labels.title}
            </h1>
            <p className="mt-5 max-w-2xl text-lg leading-8 text-white/80">
              {labels.description}
            </p>
            <form
              action={`/${locale}/recherche`}
              className="mt-8 flex flex-col gap-3 rounded-card bg-white p-3 shadow-card sm:flex-row"
              role="search"
            >
              <label className="sr-only" htmlFor="home-search">
                {labels.searchLabel}
              </label>
              <input
                className="min-h-12 min-w-0 flex-1 rounded-lg border border-line px-4 text-ink placeholder:text-muted"
                id="home-search"
                name="q"
                placeholder={labels.searchPlaceholder}
                type="search"
              />
              <button
                className="btn-primary min-h-12 rounded-lg px-6 font-semibold"
                type="submit"
              >
                {labels.searchButton}
              </button>
            </form>
          </div>
          <aside className="rounded-card border border-white/15 bg-white/10 p-6 backdrop-blur-sm">
            <p className="text-sm font-semibold text-white/70">{labels.quickAccess}</p>
            <nav aria-label={labels.quickAccess} className="mt-4 grid gap-2">
              {quickLinks.map((item, index) => (
                <a
                  className="flex min-h-12 items-center justify-between rounded-lg bg-white/10 px-4 font-semibold transition-colors hover:bg-white/20"
                  href={item.href}
                  key={item.href}
                >
                  <span>{item.label}</span>
                  <span aria-hidden="true" className="text-orange-title">
                    {String(index + 1).padStart(2, "0")}
                  </span>
                </a>
              ))}
            </nav>
          </aside>
        </div>
      </section>

      <div className="mx-auto grid max-w-wrap gap-12 px-gutter py-12 md:py-16">
        <ContentSection
          collection={content.regulations}
          empty={labels.regulationsEmpty}
          id="reglementation"
          labels={labels}
          locale={locale}
          section="regulations"
          title={labels.regulations}
        />
        <ContentSection
          collection={content.resources}
          empty={labels.resourcesEmpty}
          id="ressources"
          labels={labels}
          locale={locale}
          section="resources"
          title={labels.resources}
        />
        <ContentSection
          collection={content.glossary}
          empty={labels.glossaryEmpty}
          id="glossaire"
          labels={labels}
          locale={locale}
          section="glossary"
          title={labels.glossary}
        />
        <ContentSection
          collection={content.events}
          empty={labels.agendaEmpty}
          id="agenda"
          labels={labels}
          locale={locale}
          section="events"
          title={labels.agenda}
        />
        <section
          aria-labelledby="annuaire-title"
          className="scroll-mt-24 rounded-card bg-blue-soft p-6 md:p-8"
          id="annuaire"
        >
          <h2 className="text-2xl font-bold text-navy-900" id="annuaire-title">
            {labels.directory}
          </h2>
          <p className="mt-2 max-w-prose text-muted">{labels.directoryEmpty}</p>
          <Link
            className="mt-4 inline-flex min-h-11 items-center rounded-lg border border-blue px-4 font-semibold text-blue hover:bg-white"
            href={`/${locale}/annuaire`}
          >
            {labels.viewDirectory}
          </Link>
        </section>
      </div>
    </main>
  );
}
