"use client";

import type { ReactNode } from "react";

import { DataSourceProvider, type DataSourceKind } from "@/shared/lib/data-source";
import { SecondarySidebarProvider } from "@/shared/lib/layout";
import { SessionProvider } from "@/shared/lib/session";
import { ToastProvider } from "@/shared/ui/toast";

interface ProvidersProps {
  dataSourceKind: DataSourceKind;
  children: ReactNode;
}

export function Providers({ dataSourceKind, children }: ProvidersProps) {
  return (
    <SessionProvider>
      <DataSourceProvider kind={dataSourceKind}>
        <ToastProvider>
          <SecondarySidebarProvider>{children}</SecondarySidebarProvider>
        </ToastProvider>
      </DataSourceProvider>
    </SessionProvider>
  );
}
