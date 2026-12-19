import type { Metadata, Viewport } from "next";
import type { ReactNode } from "react";

import { Providers } from "@/core/layout";
import { UpdatePrompt } from "@/core/pwa";
import type { DataSourceKind } from "@/shared/lib/data-source";

import "./globals.css";

export const metadata: Metadata = {
  title: "Probee",
  description: "Verificación del avance de obra con evidencia fotográfica",
  manifest: "/manifest.json",
  appleWebApp: {
    capable: true,
    statusBarStyle: "black-translucent",
    title: "Probee",
  },
  icons: { apple: "/icons/apple-touch-icon.png" },
};

export const viewport: Viewport = {
  width: "device-width",
  initialScale: 1,
  themeColor: "#1d4ed8",
  viewportFit: "cover",
};

interface RootLayoutProps {
  children: ReactNode;
}

const DATA_SOURCE_KIND: DataSourceKind
  = process.env.NEXT_PUBLIC_DATA_SOURCE === "memory" ? "memory" : "http";

export default function RootLayout({ children }: RootLayoutProps) {
  return (
    <html lang="es">
      <body className="min-h-screen text-content antialiased">
        <Providers dataSourceKind={DATA_SOURCE_KIND}>{children}</Providers>
        <UpdatePrompt />
      </body>
    </html>
  );
}
