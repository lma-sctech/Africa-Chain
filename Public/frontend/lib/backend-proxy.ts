import type { NextRequest } from "next/server";

const apiUrl = () => process.env.INTERNAL_API_URL ?? "http://backend:8000";

export async function proxyBackendRequest(
  request: NextRequest,
  backendPath: string,
): Promise<Response> {
  const headers = new Headers();
  for (const name of ["content-type", "cookie", "origin", "x-csrftoken", "accept"]) {
    const value = request.headers.get(name);
    if (value) headers.set(name, value);
  }
  let body: ArrayBuffer | undefined;
  if (request.method !== "GET" && request.method !== "HEAD") {
    body = await request.arrayBuffer();
  }
  try {
    const upstream = await fetch(`${apiUrl()}${backendPath}`, {
      method: request.method,
      headers,
      body,
      cache: "no-store",
      signal: AbortSignal.timeout(8000),
      redirect: "manual",
    });
    const responseHeaders = new Headers();
    for (const name of ["content-type", "cache-control", "www-authenticate"]) {
      const value = upstream.headers.get(name);
      if (value) responseHeaders.set(name, value);
    }
    for (const cookie of upstream.headers.getSetCookie()) {
      responseHeaders.append("set-cookie", cookie);
    }
    return new Response(upstream.body, {
      status: upstream.status,
      headers: responseHeaders,
    });
  } catch {
    return Response.json(
      { detail: "Le service de compte est momentanément indisponible." },
      { status: 502 },
    );
  }
}
