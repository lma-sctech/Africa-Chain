import { notFound } from "next/navigation";
import { getTranslations, setRequestLocale } from "next-intl/server";
import { DirectoryDetailPage } from "@/components/directory-detail-page";
import { getDirectoryListing } from "@/lib/directory";

export const dynamic = "force-dynamic";

export default async function DirectoryListingRoute({
  params,
}: {
  params: Promise<{ locale: string; slug: string }>;
}) {
  const { locale, slug } = await params;
  setRequestLocale(locale);

  let listing = null;
  let loadError = false;
  try {
    listing = await getDirectoryListing(slug);
  } catch (error) {
    console.error(`Impossible de charger la fiche d’annuaire « ${slug} ».`, error);
    loadError = true;
  }
  const t = await getTranslations("directory");

  if (loadError) {
    return (
      <main className="mx-auto min-h-screen max-w-wrap px-gutter py-12" id="contenu">
        <p className="rounded-card border border-orange/30 bg-white p-5" role="alert">
          {t("loadError")}
        </p>
      </main>
    );
  }
  if (!listing) {
    notFound();
  }

  return (
    <DirectoryDetailPage
      labels={{
        back: t("back"),
        verified: t("verified"),
        country: t("country"),
        city: t("city"),
        website: t("website"),
        source: t("source"),
        sourceLink: t("sourceLink"),
        categories: t("categories"),
        claim: t("claim"),
      }}
      listing={listing}
      locale={locale}
    />
  );
}
