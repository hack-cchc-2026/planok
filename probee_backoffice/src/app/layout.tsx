import type { Metadata, Viewport } from "next";
import type { ReactNode } from "react";
import { SessionProvider } from "@/core/session";
import "./globals.css";

export const metadata: Metadata = {
  title: "Probee · Backoffice de plataforma",
  description: "Administración de organizaciones, usuarios y permisos de Probee",
  robots: { index: false, follow: false },
};

export const viewport: Viewport = {
  width: "device-width",
  initialScale: 1,
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="es">
      <body className="min-h-screen text-content antialiased">
        <SessionProvider>{children}</SessionProvider>
      </body>
    </html>
  );
}
