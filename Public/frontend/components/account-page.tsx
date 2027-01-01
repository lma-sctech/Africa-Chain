import { AccountForm } from "@/components/account-form";

export function AccountPage({
  locale,
  mode,
  title,
  description,
  labels,
  uid,
  token,
  nextPath,
}: {
  locale: string;
  mode: "register" | "login" | "verify" | "verificationSend" | "passwordReset" | "passwordResetConfirm";
  title: string;
  description: string;
  labels: Record<string, string>;
  uid?: string;
  token?: string;
  nextPath?: string;
}) {
  return (
    <main className="mx-auto grid min-h-[65vh] max-w-xl content-start gap-6 px-gutter py-10 md:py-14" id="contenu">
      <header className="grid gap-2">
        <h1 className="text-3xl font-bold text-navy-900">{title}</h1>
        <p className="text-muted">{description}</p>
      </header>
      <section className="rounded-card border border-line bg-white p-5 shadow-card md:p-7">
        <AccountForm
          labels={labels}
          locale={locale}
          mode={mode}
          nextPath={nextPath}
          token={token}
          uid={uid}
        />
      </section>
    </main>
  );
}
