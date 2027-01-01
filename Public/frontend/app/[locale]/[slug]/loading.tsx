import { getTranslations } from "next-intl/server";

export default async function ContentLoading() {
  const t = await getTranslations("contentList");

  return (
    <main
      aria-busy="true"
      className="mx-auto min-h-screen max-w-wrap px-gutter py-10 md:py-14"
      id="contenu"
    >
      <p aria-live="polite" className="mb-6 text-muted" role="status">
        {t("loading")}
      </p>
      <div aria-hidden="true" className="grid gap-6">
        <div className="grid gap-3">
          <div className="h-10 w-2/3 animate-pulse rounded-lg bg-line motion-reduce:animate-none" />
          <div className="h-5 w-full max-w-prose animate-pulse rounded-lg bg-line motion-reduce:animate-none" />
        </div>
        <div className="h-14 animate-pulse rounded-card bg-line motion-reduce:animate-none" />
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {[0, 1, 2].map((item) => (
            <div
              className="h-40 animate-pulse rounded-card bg-line motion-reduce:animate-none"
              key={item}
            />
          ))}
        </div>
      </div>
    </main>
  );
}
