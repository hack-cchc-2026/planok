"use client";

import type { ReactNode } from "react";

import { DataSourceProvider, type DataSourceKind } from "@/shared/lib/data-source";
import { SessionProvider } from "@/shared/lib/session";

interface ProvidersProps {
  dataSourceKind: DataSourceKind;
  children: ReactNode;
}

export function Providers({ dataSourceKind, children }: ProvidersProps) {
  return (
    <SessionProvider>
      <DataSourceProvider kind={dataSourceKind}>{children}</DataSourceProvider>
    </SessionProvider>
  );
}
