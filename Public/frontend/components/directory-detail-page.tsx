import Link from "next/link";
import type { DirectoryListing } from "@/lib/directory";
import { getDirectoryLabel } from "@/lib/directory";

type DirectoryDetailLabels = {
  back: string;
  verified: string;
  country: string;
  city: string;
  website: string;
  source: string;
  sourceLink: string;
  categories: string;
  claim: string;
};

function safeHttpUrl(value: string): string | null {
  if (!value) return null;
  try {
    const url = new URL(value);
    return url.protocol === "https:" || url.protocol === "http:" ? url.href : null;
  } catch {
    return null;
  }
}

export function DirectoryDetailPage({
  locale,
  listing,
  labels,
}: {
  locale: string;
  listing: DirectoryListing;
  labels: DirectoryDetailLabels;
}) {
  const websiteUrl = safeHttpUrl(listing.website);
  const sourceUrl = safeHttpUrl(listing.source_url);

  return (
    <main className="mx-auto min-h-screen max-w-wrap px-gutter py-10 md:py-14" id="contenu">
      <Link
        className="mb-6 inline-flex min-h-11 items-center font-semibold text-blue hover:underline"
        href={`/${locale}/annuaire`}
      >
        {labels.back}
      </Link>
      <article className="rounded-card border border-line bg-white p-6 shadow-card md:p-10">
        {listing.is_verified ? (
          <p className="mb-3 text-sm font-bold uppercase tracking-wide text-blue">
            {labels.verified}
          </p>
        ) : null}
        <h1 className="text-3xl font-bold leading-tight text-navy-900 md:text-4xl">
          {listing.display_name || listing.legal_name}
        </h1>
        {listing.public_description ? (
          <p className="mt-5 max-w-prose whitespace-pre-line text-lg leading-8 text-ink">
            {listing.public_description}
          </p>
        ) : null}
        <dl className="mt-6 grid gap-4 text-sm sm:grid-cols-2">
          <div>
            <dt className="font-semibold text-navy-900">{labels.country}</dt>
            <dd className="mt-1 text-muted">{getDirectoryLabel(listing.country, locale)}</dd>
          </div>
          {listing.city ? (
            <div>
              <dt className="font-semibold text-navy-900">{labels.city}</dt>
              <dd className="mt-1 text-muted">{listing.city}</dd>
            </div>
          ) : null}
          {websiteUrl ? (
            <div>
              <dt className="font-semibold text-navy-900">{labels.website}</dt>
              <dd className="mt-1">
                <a
                  className="text-blue hover:underline"
                  href={websiteUrl}
                  rel="noopener noreferrer"
                  target="_blank"
                >
                  {listing.website}
                </a>
              </dd>
            </div>
          ) : null}
          {listing.source_name ? (
            <div>
              <dt className="font-semibold text-navy-900">{labels.source}</dt>
              <dd className="mt-1 text-muted">{listing.source_name}</dd>
            </div>
          ) : null}
        </dl>
        {listing.taxons.length > 0 ? (
          <section aria-labelledby="directory-categories-title" className="mt-8">
            <h2 className="text-lg font-bold text-navy-900" id="directory-categories-title">
              {labels.categories}
            </h2>
            <ul className="mt-3 flex flex-wrap gap-2">
              {listing.taxons.map((item) => (
                <li
                  className="rounded-full bg-blue-soft px-3 py-1 text-sm font-semibold text-navy-900"
                  key={item.slug}
                >
                  {getDirectoryLabel(item, locale)}
                </li>
              ))}
            </ul>
          </section>
        ) : null}
        {sourceUrl ? (
          <p className="mt-8 border-t border-line pt-5 text-sm">
            <a
              className="font-semibold text-blue hover:underline"
              href={sourceUrl}
              rel="noopener noreferrer"
              target="_blank"
            >
              {labels.sourceLink}
            </a>
          </p>
        ) : null}
        <p className="mt-8 border-t border-line pt-5">
          <Link
            className="inline-flex min-h-11 items-center font-semibold text-blue hover:underline"
            href={`/${locale}/annuaire/${encodeURIComponent(listing.slug)}/revendiquer`}
          >
            {labels.claim}
          </Link>
        </p>
      </article>
    </main>
  );
}
