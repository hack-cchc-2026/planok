import type { DataSource } from "./data-source";
import { HttpDataSource } from "./http-data-source";
import { MemoryDataSource } from "./memory-data-source";

export type DataSourceKind = "http" | "memory";

export function createDataSource(
  kind: DataSourceKind,
  getToken: () => string | null,
  onUnauthorized: () => void,
  getProjectId: () => string | null = () => null,
): DataSource {
  if (kind === "memory")
    return new MemoryDataSource();

  return new HttpDataSource(getToken, onUnauthorized, getProjectId);
}
