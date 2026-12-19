import { type NextRequest, NextResponse } from "next/server";

import { NAME_HEADER, ROLE_HEADER } from "@/shared/lib/api";
import { HTTP_STATUS } from "@/shared/lib/api/http-status";

export const dynamic = "force-dynamic";

const FORWARDED_HEADERS = [ROLE_HEADER, NAME_HEADER, "content-type"];

interface RouteContext {
  params: Promise<{ path: string[] }>;
}

async function proxyToBackend(request: NextRequest, context: RouteContext) {
  const { path } = await context.params;
  const backendUrl = process.env.BACKEND_URL ?? "";
  const apiPrefix = process.env.API_PREFIX ?? "/api/v1";
  const targetUrl = `${backendUrl}${apiPrefix}/${path.join("/")}${request.nextUrl.search}`;

  const headers = new Headers();

  for (const headerName of FORWARDED_HEADERS) {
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
    });

    return new NextResponse(backendResponse.body, {
      status: backendResponse.status,
      headers: {
        "content-type":
          backendResponse.headers.get("content-type") ?? "application/json",
      },
    });
  } catch {
    return NextResponse.json(
      { error: "No se pudo conectar con el servidor." },
      { status: HTTP_STATUS.BAD_GATEWAY },
    );
  }
}

export const GET = proxyToBackend;
export const POST = proxyToBackend;
export const PATCH = proxyToBackend;
