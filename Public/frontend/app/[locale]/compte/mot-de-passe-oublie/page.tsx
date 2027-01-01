import { getTranslations, setRequestLocale } from "next-intl/server";
import { AccountPage } from "@/components/account-page";

export default async function PasswordResetRequestPage({
  params,
}: {
  params: Promise<{ locale: string }>;
}) {
  const { locale } = await params;
  setRequestLocale(locale);
  const t = await getTranslations("account");
  const labels = Object.fromEntries(["username", "email", "password", "identifier", "preferredLanguage", "submit", "working", "registrationSent", "verifiedSuccess", "passwordUpdated", "verificationSent", "resetSent", "verifyAction", "forgotPassword", "createAccount", "resendVerification", "haveAccount", "backToLogin", "requestError"].map((key) => [key, t(key)]));
  return <AccountPage locale={locale} mode="passwordReset" title={t("resetTitle")} description={t("resetDescription")} labels={labels} />;
}
