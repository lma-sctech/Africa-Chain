import type { NextRequest } from "next/server";
import { proxyBackendRequest } from "@/lib/backend-proxy";

export async function POST(request: NextRequest): Promise<Response> {
  return proxyBackendRequest(request, "/api/v1/directory/claims/");
}
