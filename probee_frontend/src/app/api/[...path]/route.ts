import { type NextRequest, NextResponse } from "next/server";
import { HTTP_STATUS } from "@/shared/lib/api/http-status";

export const dynamic = "force-dynamic";

const FORWARDED_HEADERS = ["authorization", "content-type", "accept", "range"];

interface RouteContext {
  params: Promise<{ path: string[] }>;
}

async function proxyToBackend(request: NextRequest, context: RouteContext) {
  const { path } = await context.params;
  if (path.some((segment) => segment === "." || segment === ".."))
    return NextResponse.json({ error: "Ruta no válida." }, { status: HTTP_STATUS.BAD_REQUEST });

  // La API de plataforma solo se usa desde el backoffice.
  if (path[0] === "platform")
    return NextResponse.json({ error: "No se encontró el recurso" }, { status: HTTP_STATUS.NOT_FOUND });

  const backendUrl = process.env.BACKEND_URL ?? "";
  const apiPrefix = process.env.API_PREFIX ?? "/api/v1";
  const targetUrl = `${backendUrl}${apiPrefix}/${path.map(encodeURIComponent).join("/")}${request.nextUrl.search}`;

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

    const responseHeaders = new Headers();
    for (const headerName of ["content-type", "content-disposition", "cache-control", "content-range", "accept-ranges"]) {
      const headerValue = backendResponse.headers.get(headerName);
      if (headerValue)
        responseHeaders.set(headerName, headerValue);
    }

    return new NextResponse(backendResponse.body, {
      status: backendResponse.status,
      headers: responseHeaders,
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
export const PUT = proxyToBackend;
export const DELETE = proxyToBackend;
