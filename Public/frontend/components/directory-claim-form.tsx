"use client";

import { useState } from "react";

export function DirectoryClaimForm({
  organization,
  labels,
}: {
  organization: string;
  labels: Record<string, string>;
}) {
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function submit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const data = new FormData(event.currentTarget);
    setBusy(true);
    setError("");
    setMessage("");
    let csrf: string | null = null;
    try {
      const csrfResponse = await fetch("/api/account/csrf/", { cache: "no-store" });
      csrf = csrfResponse.ok ? (await csrfResponse.json() as { csrfToken?: string }).csrfToken ?? null : null;
    } catch {
      setBusy(false);
      setError(labels.unavailable);
      return;
    }
    if (!csrf) {
      setBusy(false);
      setError(labels.unavailable);
      return;
    }
    let response: Response;
    try {
      response = await fetch("/api/directory/claims/", {
        method: "POST",
        cache: "no-store",
        headers: { "Content-Type": "application/json", "X-CSRFToken": csrf },
        body: JSON.stringify({
          organization,
          evidence_url: String(data.get("evidence_url") ?? ""),
          message: String(data.get("message") ?? ""),
        }),
      });
    } catch {
      setBusy(false);
      setError(labels.unavailable);
      return;
    }
    setBusy(false);
    if (response.status === 201) {
      setMessage(labels.submitted);
    } else if (response.status === 409) {
      setError(labels.duplicate);
    } else if (response.status === 503) {
      setError(labels.closed);
    } else if (response.status === 403) {
      setError(labels.signInRequired);
    } else {
      setError(labels.invalid);
    }
  }

  return (
    <form className="grid gap-4" method="post" onSubmit={submit}>
      <div className="grid gap-2">
        <label className="font-semibold text-navy-900" htmlFor="claim-evidence">{labels.evidence}</label>
        <input className="min-h-12 rounded-lg border border-line px-4" id="claim-evidence" maxLength={2048} name="evidence_url" required type="url" />
      </div>
      <div className="grid gap-2">
        <label className="font-semibold text-navy-900" htmlFor="claim-message">{labels.message}</label>
        <textarea className="min-h-32 rounded-lg border border-line p-4" id="claim-message" maxLength={5000} name="message" />
      </div>
      <button className="btn-primary min-h-12 rounded-lg px-5 font-semibold" disabled={busy} type="submit">{busy ? labels.working : labels.submit}</button>
      {message ? <p role="status">{message}</p> : null}
      {error ? <p role="alert">{error}</p> : null}
    </form>
  );
}
