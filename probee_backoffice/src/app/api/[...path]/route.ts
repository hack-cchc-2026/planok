import { type NextRequest, NextResponse } from "next/server";
import { HTTP_STATUS } from "@/shared/lib/api/http-status";

export const dynamic = "force-dynamic";

const FORWARDED_HEADERS = ["authorization", "content-type", "accept"];
// El backoffice solo puede hablar con la API de plataforma.
const PLATFORM_PREFIX = "platform";

interface RouteContext {
  params: Promise<{ path: string[] }>;
}

async function proxyToBackend(request: NextRequest, context: RouteContext) {
  const { path } = await context.params;
  if (path.some((segment) => segment === "." || segment === ".."))
    return NextResponse.json({ error: "Ruta no válida." }, { status: HTTP_STATUS.BAD_REQUEST });

  const backendUrl = process.env.BACKEND_URL ?? "";
  const apiPrefix = process.env.API_PREFIX ?? "/api/v1";
  const safePath = path.map(encodeURIComponent).join("/");
  const targetUrl = `${backendUrl}${apiPrefix}/${PLATFORM_PREFIX}/${safePath}${request.nextUrl.search}`;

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

    const contentType = backendResponse.headers.get("content-type");
    return new NextResponse(backendResponse.body, {
      status: backendResponse.status,
      headers: contentType ? { "content-type": contentType } : undefined,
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
