"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { accountRequest } from "@/lib/account-api";

type AccountFormMode =
  | "register"
  | "login"
  | "verify"
  | "verificationSend"
  | "passwordReset"
  | "passwordResetConfirm";

export function AccountForm({
  locale,
  mode,
  labels,
  uid,
  token,
  nextPath,
}: {
  locale: string;
  mode: AccountFormMode;
  labels: Record<string, string>;
  uid?: string;
  token?: string;
  nextPath?: string;
}) {
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [busy, setBusy] = useState(false);
  const [hydrated, setHydrated] = useState(false);

  useEffect(() => {
    const frame = window.requestAnimationFrame(() => setHydrated(true));
    return () => window.cancelAnimationFrame(frame);
  }, []);

  async function submit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setSuccess("");
    setBusy(true);
    const form = new FormData(event.currentTarget);
    let path = "";
    const body: Record<string, string> = {};
    if (mode === "register") {
      path = "register";
      for (const field of ["username", "email", "password"]) {
        body[field] = String(form.get(field) ?? "");
      }
      body.preferred_language = locale;
    } else if (mode === "login") {
      path = "session";
      body.identifier = String(form.get("identifier") ?? "");
      body.password = String(form.get("password") ?? "");
    } else if (mode === "verificationSend") {
      path = "verification/send";
      body.email = String(form.get("email") ?? "");
    } else if (mode === "passwordReset") {
      path = "password-reset";
      body.email = String(form.get("email") ?? "");
    } else if (mode === "verify") {
      path = "verification/confirm";
      body.uid = uid ?? "";
      body.token = token ?? "";
    } else {
      path = "password-reset/confirm";
      body.uid = uid ?? "";
      body.token = token ?? "";
      body.password = String(form.get("password") ?? "");
    }

    const result = await accountRequest<Record<string, unknown>>(path, "POST", body);
    setBusy(false);
    if (!result.ok) {
      setError(labels.requestError);
      return;
    }
    if (mode === "login") {
      let safeNext = `/${locale}/compte/profil`;
      if (nextPath?.startsWith("/") && !nextPath.startsWith("//")) {
        try {
          if (new URL(nextPath, window.location.origin).origin === window.location.origin) {
            safeNext = nextPath;
          }
        } catch {
          // Ignore malformed return paths and use the account profile.
        }
      }
      window.location.assign(safeNext);
      return;
    }
    if (mode === "verify") {
      setSuccess(labels.verifiedSuccess);
      return;
    }
    if (mode === "passwordResetConfirm") {
      setSuccess(labels.passwordUpdated);
      return;
    }
    setSuccess(
      mode === "register"
        ? labels.registrationSent
        : mode === "passwordReset"
          ? labels.resetSent
          : labels.verificationSent,
    );
  }

  const fields = mode === "register"
    ? ["username", "email", "password"]
    : mode === "login"
      ? ["identifier", "password"]
      : mode === "verificationSend" || mode === "passwordReset"
        ? ["email"]
        : mode === "passwordResetConfirm"
          ? ["password"]
          : [];

  return (
    <div className="grid gap-5">
      <form className="grid gap-4" data-hydrated={hydrated ? "true" : undefined} method="post" onSubmit={submit}>
        {fields.map((field) => (
          <div className="grid gap-2" key={field}>
            <label className="font-semibold text-navy-900" htmlFor={`account-${field}`}>
              {labels[field]}
            </label>
            <input
              autoComplete={field === "password" ? (mode === "passwordResetConfirm" ? "new-password" : mode === "login" ? "current-password" : "new-password") : field === "identifier" ? "username" : field}
              className="min-h-12 rounded-lg border border-line px-4"
              id={`account-${field}`}
              maxLength={field === "username" ? 150 : undefined}
              minLength={field === "password" ? 8 : undefined}
              name={field}
              required
              type={field === "password" ? "password" : field === "email" ? "email" : "text"}
            />
          </div>
        ))}
        <button className="btn-primary min-h-12 rounded-lg px-5 font-semibold" disabled={busy} type="submit">
          {busy ? labels.working : mode === "verify" ? labels.verifyAction : labels.submit}
        </button>
      </form>
      {error ? <p className="rounded-lg border border-orange/30 bg-white p-4" role="alert">{error}</p> : null}
      {success ? <p className="rounded-lg border border-blue/20 bg-white p-4" role="status">{success}</p> : null}
      {mode === "login" ? (
        <div className="grid justify-start gap-2 text-sm">
          <Link className="font-semibold text-blue hover:underline" href={`/${locale}/compte/mot-de-passe-oublie`}>{labels.forgotPassword}</Link>
          <Link className="font-semibold text-blue hover:underline" href={`/${locale}/compte/inscription`}>{labels.createAccount}</Link>
          <Link className="font-semibold text-blue hover:underline" href={`/${locale}/compte/verification`}>{labels.resendVerification}</Link>
        </div>
      ) : mode === "register" ? (
        <Link className="font-semibold text-blue hover:underline" href={`/${locale}/compte/connexion`}>{labels.haveAccount}</Link>
      ) : mode === "verify" || mode === "passwordResetConfirm" ? (
        <Link className="font-semibold text-blue hover:underline" href={`/${locale}/compte/connexion`}>{labels.backToLogin}</Link>
      ) : null}
    </div>
  );
}
