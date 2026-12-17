"use client";

import { useEffect, useState } from "react";

type DirectoryClaim = {
  id: number;
  organization_slug: string;
  organization_name: string;
  status: "pending" | "approved" | "rejected";
  created_at: string;
  decided_at: string | null;
};

type DirectoryClaimPage = {
  count: number;
  next: string | null;
  previous: string | null;
  results: DirectoryClaim[];
};

type LoadedClaimPage = DirectoryClaimPage & { pageNumber: number };

export function DirectoryClaimHistory({
  locale,
  labels,
}: {
  locale: string;
  labels: Record<string, string>;
}) {
  const [pageNumber, setPageNumber] = useState(1);
  const [page, setPage] = useState<LoadedClaimPage | null>(null);
  const [failedPageNumber, setFailedPageNumber] = useState<number | null>(null);
  const loading = page?.pageNumber !== pageNumber && failedPageNumber !== pageNumber;
  const failed = failedPageNumber === pageNumber;

  useEffect(() => {
    const controller = new AbortController();
    fetch(`/api/directory/claims/?page=${pageNumber}`, {
      cache: "no-store",
      signal: controller.signal,
    })
      .then(async (response) => {
        if (!response.ok) throw new Error("Claim history unavailable");
        return (await response.json()) as DirectoryClaimPage;
      })
      .then((result) => {
        setPage({ ...result, pageNumber });
        setFailedPageNumber(null);
      })
      .catch((error: unknown) => {
        if (error instanceof Error && error.name === "AbortError") return;
        setFailedPageNumber(pageNumber);
      });
    return () => controller.abort();
  }, [pageNumber]);

  const formatDate = (value: string) =>
    new Intl.DateTimeFormat(locale, { dateStyle: "medium" }).format(new Date(value));

  return (
    <section aria-labelledby="claim-history-title" className="grid gap-4">
      <h2 className="text-xl font-bold text-navy-900" id="claim-history-title">
        {labels.historyTitle}
      </h2>
      {loading ? <p role="status">{labels.historyLoading}</p> : null}
      {failed ? <p role="alert">{labels.historyError}</p> : null}
      {!loading && !failed && page?.results.length === 0 ? (
        <p>{labels.historyEmpty}</p>
      ) : null}
      {page?.results.length ? (
        <>
          <ul className="grid gap-3">
            {page.results.map((claim) => (
              <li className="rounded-lg border border-line p-4" key={claim.id}>
                <h3 className="font-semibold text-navy-900">{claim.organization_name}</h3>
                <dl className="mt-2 grid gap-1 text-sm sm:grid-cols-2">
                  <div>
                    <dt className="inline font-semibold">{labels.historyStatus}: </dt>
                    <dd className="inline">{labels[claim.status]}</dd>
                  </div>
                  <div>
                    <dt className="inline font-semibold">{labels.historySubmitted}: </dt>
                    <dd className="inline">{formatDate(claim.created_at)}</dd>
                  </div>
                  {claim.decided_at ? (
                    <div>
                      <dt className="inline font-semibold">{labels.historyDecision}: </dt>
                      <dd className="inline">{formatDate(claim.decided_at)}</dd>
                    </div>
                  ) : null}
                </dl>
              </li>
            ))}
          </ul>
          {page.count > 24 ? (
            <nav aria-label={labels.historyPagination} className="flex items-center gap-4">
              <button
                className="font-semibold text-blue hover:underline disabled:text-muted"
                disabled={!page.previous || loading}
                onClick={() => setPageNumber((current) => current - 1)}
                type="button"
              >
                {labels.historyPrevious}
              </button>
              <span aria-live="polite">
                {labels.historyPage} {pageNumber}
              </span>
              <button
                className="font-semibold text-blue hover:underline disabled:text-muted"
                disabled={!page.next || loading}
                onClick={() => setPageNumber((current) => current + 1)}
                type="button"
              >
                {labels.historyNext}
              </button>
            </nav>
          ) : null}
        </>
      ) : null}
    </section>
  );
}
