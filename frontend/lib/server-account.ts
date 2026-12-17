import { cookies } from "next/headers";
import type { PublicAccount } from "@/lib/account-api";

export async function loadCurrentAccount(): Promise<PublicAccount | null> {
  const cookieStore = await cookies();
  const cookieHeader = cookieStore.getAll().map(({ name, value }) => `${name}=${value}`).join("; ");
  if (!cookieHeader) return null;
  try {
    const response = await fetch(
      `${process.env.INTERNAL_API_URL ?? "http://backend:8000"}/api/v1/accounts/me/`,
      { headers: { cookie: cookieHeader }, cache: "no-store", signal: AbortSignal.timeout(5000) },
    );
    if (!response.ok) return null;
    return (await response.json()) as PublicAccount;
  } catch {
    return null;
  }
}
