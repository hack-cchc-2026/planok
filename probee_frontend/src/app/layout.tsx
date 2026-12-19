import type { Metadata, Viewport } from "next";
import type { ReactNode } from "react";

import { Providers } from "@/core/layout";
import type { DataSourceKind } from "@/shared/lib/data-source";

import "./globals.css";

export const metadata: Metadata = {
  title: "Probee",
  description: "Verificación del avance de obra con evidencia fotográfica",
};

export const viewport: Viewport = {
  width: "device-width",
  initialScale: 1,
};

interface RootLayoutProps {
  children: ReactNode;
}

const DATA_SOURCE_KIND: DataSourceKind
  = process.env.NEXT_PUBLIC_DATA_SOURCE === "memory" ? "memory" : "http";

export default function RootLayout({ children }: RootLayoutProps) {
  return (
    <html lang="es">
      <body className="bg-white text-base text-gray-900 antialiased">
        <Providers dataSourceKind={DATA_SOURCE_KIND}>{children}</Providers>
      </body>
    </html>
  );
}
