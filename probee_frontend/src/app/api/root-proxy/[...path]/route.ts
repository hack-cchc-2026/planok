import { type NextRequest, NextResponse } from "next/server";
import { HTTP_STATUS } from "@/shared/lib/api/http-status";

export const dynamic = "force-dynamic";

const ALLOWED_PREFIXES = new Set([".well-known", "oauth", "mcp"]);
const FORWARDED_REQUEST_HEADERS = [
  "authorization",
  "content-type",
  "accept",
  "origin",
  "mcp-protocol-version",
  "mcp-session-id",
];
const FORWARDED_RESPONSE_HEADERS = [
  "content-type",
  "location",
  "www-authenticate",
  "cache-control",
  "pragma",
  "x-frame-options",
  "content-security-policy",
  "referrer-policy",
  "allow",
  "mcp-session-id",
];

interface RouteContext {
  params: Promise<{ path: string[] }>;
}

async function proxyRootToBackend(request: NextRequest, context: RouteContext) {
  const { path } = await context.params;
  if (!path[0] || !ALLOWED_PREFIXES.has(path[0]) || path.some((segment) => segment === "." || segment === ".."))
    return NextResponse.json({ error: "not_found" }, { status: HTTP_STATUS.NOT_FOUND });

  const backendUrl = process.env.BACKEND_URL ?? "";
  const targetUrl = `${backendUrl}/${path.map(encodeURIComponent).join("/")}${request.nextUrl.search}`;

  const headers = new Headers();
  for (const headerName of FORWARDED_REQUEST_HEADERS) {
    const headerValue = request.headers.get(headerName);
    if (headerValue)
      headers.set(headerName, headerValue);
  }

  const hasBody = request.method !== "GET" && request.method !== "HEAD";
  try {
    const backendResponse = await fetch(targetUrl, {
      method: request.method,
      headers,
      body: hasBody ? await request.arrayBuffer() : undefined,
      cache: "no-store",
      redirect: "manual",
    });

    const responseHeaders = new Headers();
    for (const headerName of FORWARDED_RESPONSE_HEADERS) {
      const headerValue = backendResponse.headers.get(headerName);
      if (headerValue)
        responseHeaders.set(headerName, headerValue);
    }
    return new NextResponse(backendResponse.body, { status: backendResponse.status, headers: responseHeaders });
  } catch {
    return NextResponse.json({ error: "No se pudo conectar con el servidor." }, { status: HTTP_STATUS.BAD_GATEWAY });
  }
}

export const GET = proxyRootToBackend;
export const POST = proxyRootToBackend;
export const DELETE = proxyRootToBackend;
