import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { getTranslations, setRequestLocale } from "next-intl/server";
import { StandardPage } from "@/components/standard-page";
import { getPagePreview } from "@/lib/wagtail";

export const dynamic = "force-dynamic";

export const metadata: Metadata = {
  robots: {
    index: false,
  },
};

export default async function PreviewPage({
  params,
  searchParams,
}: {
  params: Promise<{ locale: string }>;
  searchParams: Promise<{ content_type?: string; token?: string }>;
}) {
  const [{ locale }, query] = await Promise.all([params, searchParams]);
  setRequestLocale(locale);

  const { content_type: contentType, token } = query;
  if (!contentType || !token) {
    notFound();
  }

  const page = await getPagePreview(contentType, token);
  if (!page) {
    notFound();
  }

  const t = await getTranslations("preview");
  return (
    <main className="mx-auto min-h-screen max-w-wrap px-gutter py-12" id="contenu">
      <p className="mb-6 rounded-card border-s-4 border-orange bg-white p-4 font-semibold text-navy-900 shadow-card" role="status">
        {t("banner")}
      </p>
      <StandardPage title={page.title} intro={page.intro} />
    </main>
  );
}
