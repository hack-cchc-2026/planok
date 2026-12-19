import { type NextRequest, NextResponse } from "next/server";

// Las rutas públicas de OAuth y MCP viven en la raíz del dominio (lo exige la especificación MCP).
// Se reescriben al route handler que las reenvía al backend.
export function middleware(request: NextRequest) {
  const url = request.nextUrl.clone();
  url.pathname = `/api/root-proxy${request.nextUrl.pathname}`;
  return NextResponse.rewrite(url);
}

export const config = {
  matcher: ["/.well-known/:path*", "/oauth/:path*", "/mcp/:path*"],
};
