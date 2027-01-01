import { NextRequest, NextResponse } from "next/server";

export function GET(request: NextRequest) {
  const contentType = request.nextUrl.searchParams.get("content_type");
  const token = request.nextUrl.searchParams.get("token");

  if (!contentType || !token) {
    return new NextResponse(null, { status: 400 });
  }

  const previewUrl = new URL(
    "/fr/apercu",
    process.env.FRONTEND_BASE_URL ?? request.nextUrl.origin,
  );
  previewUrl.searchParams.set("content_type", contentType);
  previewUrl.searchParams.set("token", token);
  return NextResponse.redirect(previewUrl, 307);
}
