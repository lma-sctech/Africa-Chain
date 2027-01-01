import { getTranslations, setRequestLocale } from "next-intl/server";
import { AccountPage } from "@/components/account-page";

export default async function PasswordResetConfirmPage({
  params,
  searchParams,
}: {
  params: Promise<{ locale: string }>;
  searchParams: Promise<{ uid?: string; token?: string }>;
}) {
  const [{ locale }, query] = await Promise.all([params, searchParams]);
  setRequestLocale(locale);
  const t = await getTranslations("account");
  const labels = Object.fromEntries(["username", "email", "password", "identifier", "preferredLanguage", "submit", "working", "registrationSent", "verifiedSuccess", "passwordUpdated", "verificationSent", "resetSent", "verifyAction", "forgotPassword", "createAccount", "resendVerification", "haveAccount", "backToLogin", "requestError"].map((key) => [key, t(key)]));
  return <AccountPage locale={locale} mode="passwordResetConfirm" title={t("resetConfirmTitle")} description={t("resetConfirmDescription")} labels={labels} uid={query.uid} token={query.token} />;
}
