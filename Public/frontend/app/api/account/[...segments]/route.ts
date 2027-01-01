import type { NextRequest } from "next/server";
import { proxyBackendRequest } from "@/lib/backend-proxy";

const routes: Record<string, { path: string; methods: string[] }> = {
  csrf: { path: "csrf/", methods: ["GET"] },
  register: { path: "register/", methods: ["POST"] },
  session: { path: "session/", methods: ["POST", "DELETE"] },
  me: { path: "me/", methods: ["GET", "PATCH"] },
  "verification/send": { path: "verification/send/", methods: ["POST"] },
  "verification/confirm": { path: "verification/confirm/", methods: ["POST"] },
  "password-reset": { path: "password-reset/", methods: ["POST"] },
  "password-reset/confirm": { path: "password-reset/confirm/", methods: ["POST"] },
};

type RouteContext = { params: Promise<{ segments: string[] }> };

async function handle(request: NextRequest, context: RouteContext): Promise<Response> {
  const { segments } = await context.params;
  const route = routes[segments.join("/")];
  if (!route || !route.methods.includes(request.method)) {
    return Response.json({ detail: "Route introuvable." }, { status: 404 });
  }
  return proxyBackendRequest(request, `/api/v1/accounts/${route.path}`);
}

export const GET = handle;
export const POST = handle;
export const PATCH = handle;
export const DELETE = handle;
