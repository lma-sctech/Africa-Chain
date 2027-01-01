"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { accountRequest, type PublicAccount } from "@/lib/account-api";

export function AccountProfileForm({
  account,
  labels,
  locale,
}: {
  account: PublicAccount;
  labels: Record<string, string>;
  locale: string;
}) {
  const router = useRouter();
  const [language, setLanguage] = useState(account.preferred_language);
  const [status, setStatus] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function save(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setBusy(true);
    setError("");
    setStatus("");
    const result = await accountRequest<PublicAccount>("me", "PATCH", {
      preferred_language: language,
    });
    setBusy(false);
    if (result.ok) setStatus(labels.saved);
    else setError(labels.requestError);
  }

  async function logout() {
    setBusy(true);
    const result = await accountRequest<undefined>("session", "DELETE");
    setBusy(false);
    if (result.ok) {
      router.replace(`/${locale}/compte/connexion`);
      router.refresh();
    } else {
      setError(labels.requestError);
    }
  }

  return (
    <div className="grid gap-5">
      <dl className="grid gap-4 rounded-lg bg-blue-soft/40 p-4 sm:grid-cols-2">
        <div><dt className="font-semibold text-navy-900">{labels.username}</dt><dd>{account.username}</dd></div>
        <div><dt className="font-semibold text-navy-900">{labels.email}</dt><dd>{account.email}</dd></div>
        <div><dt className="font-semibold text-navy-900">{labels.emailStatus}</dt><dd>{account.email_verified ? labels.verified : labels.unverified}</dd></div>
      </dl>
      <form className="grid gap-3" method="post" onSubmit={save}>
        <label className="grid gap-2 font-semibold text-navy-900" htmlFor="preferred-language">
          {labels.preferredLanguage}
          <select className="min-h-12 rounded-lg border border-line bg-white px-3 font-normal" id="preferred-language" onChange={(event) => setLanguage(event.target.value as typeof language)} value={language}>
            <option value="fr">{"Fran\u00e7ais"}</option>
            <option value="en">English</option>
            <option value="ar">{"\u0627\u0644\u0639\u0631\u0628\u064a\u0629"}</option>
          </select>
        </label>
        <button className="btn-primary min-h-12 rounded-lg px-5 font-semibold" disabled={busy} type="submit">{labels.save}</button>
      </form>
      {status ? <p role="status">{status}</p> : null}
      {error ? <p role="alert">{error}</p> : null}
      <button className="min-h-11 justify-self-start font-semibold text-blue hover:underline" disabled={busy} onClick={() => void logout()} type="button">{labels.logout}</button>
    </div>
  );
}
