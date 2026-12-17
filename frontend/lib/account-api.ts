export type PublicAccount = {
  username: string;
  email: string;
  email_verified: boolean;
  preferred_language: "fr" | "en" | "ar";
};

type AccountResult<T> = { ok: true; data: T } | { ok: false };

export async function accountRequest<T>(
  path: string,
  method: "POST" | "PATCH" | "DELETE",
  body: Record<string, string> = {},
): Promise<AccountResult<T>> {
  try {
    const csrfResponse = await fetch("/api/account/csrf/", { cache: "no-store" });
    if (!csrfResponse.ok) {
      return { ok: false };
    }
    const csrfPayload = (await csrfResponse.json()) as { csrfToken?: unknown };
    if (typeof csrfPayload.csrfToken !== "string") {
      return { ok: false };
    }
    const response = await fetch(`/api/account/${path}/`, {
      method,
      cache: "no-store",
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": csrfPayload.csrfToken,
      },
      body: method === "DELETE" ? undefined : JSON.stringify(body),
    });
    if (!response.ok) return { ok: false };
    if (response.status === 204) return { ok: true, data: undefined as T };
    return { ok: true, data: (await response.json()) as T };
  } catch {
    return { ok: false };
  }
}
