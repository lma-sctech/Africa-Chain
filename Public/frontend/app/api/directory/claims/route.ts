import type { NextRequest } from "next/server";
import { proxyBackendRequest } from "@/lib/backend-proxy";

export async function GET(request: NextRequest): Promise<Response> {
  const search = new URLSearchParams();
  for (const key of ["page", "page_size"]) {
    const value = request.nextUrl.searchParams.get(key);
    if (value) search.set(key, value);
  }
  const query = search.size ? `?${search.toString()}` : "";
  return proxyBackendRequest(request, `/api/v1/directory/claims/${query}`);
}

export async function POST(request: NextRequest): Promise<Response> {
  return proxyBackendRequest(request, "/api/v1/directory/claims/");
}
