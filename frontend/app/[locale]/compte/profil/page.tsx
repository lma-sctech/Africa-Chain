import { redirect } from "next/navigation";
import { getTranslations, setRequestLocale } from "next-intl/server";
import { AccountProfileForm } from "@/components/account-profile-form";
import { loadCurrentAccount } from "@/lib/server-account";

export default async function AccountProfilePage({
  params,
}: {
  params: Promise<{ locale: string }>;
}) {
  const { locale } = await params;
  setRequestLocale(locale);
  const account = await loadCurrentAccount();
  if (!account) redirect(`/${locale}/compte/connexion?next=/${locale}/compte/profil`);
  const t = await getTranslations("account");
  const labels = Object.fromEntries(["username", "email", "emailStatus", "verified", "unverified", "preferredLanguage", "save", "saved", "logout", "requestError"].map((key) => [key, t(key)]));
  return (
    <main className="mx-auto grid min-h-[65vh] max-w-2xl content-start gap-6 px-gutter py-10 md:py-14" id="contenu">
      <header><h1 className="text-3xl font-bold text-navy-900">{t("profileTitle")}</h1><p className="mt-2 text-muted">{t("profileDescription")}</p></header>
      <section className="rounded-card border border-line bg-white p-5 shadow-card md:p-7">
        <AccountProfileForm account={account} labels={labels} locale={locale} />
      </section>
    </main>
  );
}
