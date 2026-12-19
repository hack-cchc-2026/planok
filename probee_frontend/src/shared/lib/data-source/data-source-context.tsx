"use client";

import {
  createContext,
  useContext,
  useMemo,
  useRef,
  type ReactNode,
} from "react";
import { useSession } from "../session";
import type { DataSource } from "./data-source";
import { createDataSource, type DataSourceKind } from "./create-data-source";

const DataSourceContext = createContext<DataSource | null>(null);

interface DataSourceProviderProps {
  kind: DataSourceKind;
  children: ReactNode;
}

export function DataSourceProvider({ kind, children }: DataSourceProviderProps) {
  const { session, signOut } = useSession();
  const tokenRef = useRef<string | null>(session?.accessToken ?? null);
  const signOutRef = useRef(signOut);

  tokenRef.current = session?.accessToken ?? null;
  signOutRef.current = signOut;

  const dataSource = useMemo(
    () => createDataSource(kind, () => tokenRef.current, () => signOutRef.current()),
    [kind],
  );

  return (
    <DataSourceContext.Provider value={dataSource}>
      {children}
    </DataSourceContext.Provider>
  );
}

export function useDataSource(): DataSource {
  const dataSource = useContext(DataSourceContext);
  if (!dataSource)
    throw new Error("useDataSource must be used inside DataSourceProvider");
  return dataSource;
}
