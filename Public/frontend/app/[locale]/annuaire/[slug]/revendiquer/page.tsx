import { redirect, notFound } from "next/navigation";
import { getTranslations, setRequestLocale } from "next-intl/server";
import { DirectoryClaimForm } from "@/components/directory-claim-form";
import { getDirectoryListing } from "@/lib/directory";
import { loadCurrentAccount } from "@/lib/server-account";

export const dynamic = "force-dynamic";

export default async function ClaimDirectoryListingPage({
  params,
}: {
  params: Promise<{ locale: string; slug: string }>;
}) {
  const { locale, slug } = await params;
  setRequestLocale(locale);
  const account = await loadCurrentAccount();
  if (!account) {
    const next = `/${locale}/annuaire/${encodeURIComponent(slug)}/revendiquer`;
    redirect(`/${locale}/compte/connexion?next=${encodeURIComponent(next)}`);
  }
  let listing;
  let loadError = false;
  try {
    listing = await getDirectoryListing(slug);
  } catch {
    listing = null;
    loadError = true;
  }
  const t = await getTranslations("directoryClaim");
  if (loadError) {
    return (
      <main className="mx-auto min-h-[65vh] max-w-2xl px-gutter py-10 md:py-14" id="contenu">
        <p className="rounded-card border border-orange/30 bg-white p-5" role="alert">{t("loadError")}</p>
      </main>
    );
  }
  if (!listing) notFound();
  const labels = Object.fromEntries(["evidence", "message", "submit", "working", "submitted", "duplicate", "closed", "signInRequired", "unavailable", "invalid"].map((key) => [key, t(key)]));
  return (
    <main className="mx-auto grid min-h-[65vh] max-w-2xl content-start gap-6 px-gutter py-10 md:py-14" id="contenu">
      <header><h1 className="text-3xl font-bold text-navy-900">{t("title")}</h1><p className="mt-2 text-muted">{listing.display_name || listing.legal_name}</p></header>
      <section className="rounded-card border border-line bg-white p-5 shadow-card md:p-7">
        <DirectoryClaimForm labels={labels} organization={slug} />
      </section>
    </main>
  );
}
