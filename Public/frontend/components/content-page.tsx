import Link from "next/link";
import { CmsImage } from "@/components/cms-image";
import type { WagtailContentPage } from "@/lib/wagtail";

type ContentLabels = {
  home: string;
  standard: string;
  regulation: string;
  resource: string;
  glossary: string;
  event: string;
  news: string;
  source: string;
  date: string;
  openSource: string;
  resourceLink: string;
  registrationLink: string;
  location: string;
  imageUnavailable: string;
  imageCredit: string;
};

function getTypeLabel(type: string, labels: ContentLabels): string {
  switch (type) {
    case "cms.RegulationPage":
      return labels.regulation;
    case "cms.ResourcePage":
      return labels.resource;
    case "cms.GlossaryPage":
      return labels.glossary;
    case "cms.EventPage":
      return labels.event;
    case "cms.NewsPage":
      return labels.news;
    default:
      return labels.standard;
  }
}

function safeHttpUrl(value: string | undefined): string | null {
  if (!value) {
    return null;
  }
  try {
    const url = new URL(value);
    return url.protocol === "https:" || url.protocol === "http:" ? url.href : null;
  } catch {
    return null;
  }
}

function formatDate(value: string | null | undefined, locale: string): string | null {
  if (!value || Number.isNaN(Date.parse(value))) {
    return null;
  }
  return new Intl.DateTimeFormat(locale, { dateStyle: "long" }).format(new Date(value));
}

export function ContentPage({
  page,
  locale,
  labels,
}: {
  page: WagtailContentPage;
  locale: string;
  labels: ContentLabels;
}) {
  const isNewsPage = page.meta.type === "cms.NewsPage";
  const body = isNewsPage ? page.body : page.intro ?? page.definition;
  const sourceUrl = safeHttpUrl(page.source_url);
  const resourceUrl = safeHttpUrl(page.resource_url);
  const registrationUrl = safeHttpUrl(page.registration_url);
  const date = page.issue_date ?? page.starts_at ?? page.meta.first_published_at;
  const pageDate = formatDate(date, locale);

  return (
    <main className="mx-auto min-h-screen max-w-wrap px-gutter py-10 md:py-14" id="contenu">
      <Link
        className="mb-6 inline-flex min-h-11 items-center font-semibold text-blue hover:underline"
        href={`/${locale}`}
      >
        {labels.home}
      </Link>
      <article className="rounded-card border border-line bg-white p-6 shadow-card md:p-10">
        <p className="mb-3 text-sm font-bold uppercase tracking-wide text-orange">
          {getTypeLabel(page.meta.type, labels)}
        </p>
        <h1 className="text-3xl font-bold leading-tight text-navy-900 md:text-4xl">
          {page.title}
        </h1>
        {isNewsPage && page.intro ? (
          <p className="mt-5 max-w-prose text-lg leading-8 text-ink">{page.intro}</p>
        ) : null}
        <CmsImage
          alt={page.cover_image_alt}
          credit={page.cover_image_credit}
          creditLabel={labels.imageCredit}
          imageClassName="max-h-[28rem] w-full rounded-card object-cover"
          rendition={page.cover_image_rendition}
          unavailableLabel={labels.imageUnavailable}
        />
        {body ? <p className="mt-5 max-w-prose whitespace-pre-line text-lg leading-8 text-ink">{body}</p> : null}
        <dl className="mt-6 grid gap-3 text-sm text-muted sm:grid-cols-2">
          {page.source_name ? (
            <div>
              <dt className="font-semibold text-ink">{labels.source}</dt>
              <dd>{page.source_name}</dd>
            </div>
          ) : null}
          {page.location ? (
            <div>
              <dt className="font-semibold text-ink">{labels.location}</dt>
              <dd>{page.location}</dd>
            </div>
          ) : null}
          {pageDate ? (
            <div>
              <dt className="font-semibold text-ink">{labels.date}</dt>
              <dd>
                <time dateTime={date ?? undefined}>
                  {pageDate}
                </time>
              </dd>
            </div>
          ) : null}
        </dl>
        <div className="mt-8 flex flex-wrap gap-3">
          {sourceUrl ? (
            <a
              className="btn-primary inline-flex min-h-11 items-center rounded-lg px-4 font-semibold"
              href={sourceUrl}
              rel="noopener noreferrer"
              target="_blank"
            >
              {labels.openSource}
            </a>
          ) : null}
          {resourceUrl ? (
            <a
              className="inline-flex min-h-11 items-center rounded-lg border border-line px-4 font-semibold text-navy-900 hover:bg-blue-soft"
              href={resourceUrl}
              rel="noopener noreferrer"
              target="_blank"
            >
              {labels.resourceLink}
            </a>
          ) : null}
          {registrationUrl ? (
            <a
              className="inline-flex min-h-11 items-center rounded-lg border border-line px-4 font-semibold text-navy-900 hover:bg-blue-soft"
              href={registrationUrl}
              rel="noopener noreferrer"
              target="_blank"
            >
              {labels.registrationLink}
            </a>
          ) : null}
        </div>
      </article>
    </main>
  );
}
