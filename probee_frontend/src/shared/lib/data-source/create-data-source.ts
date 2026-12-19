import type { Actor } from "@/types";

import type { DataSource } from "./data-source";
import { HttpDataSource } from "./http-data-source";
import { MemoryDataSource } from "./memory-data-source";

export type DataSourceKind = "http" | "memory";

export function createDataSource(
  kind: DataSourceKind,
  getActor: () => Actor | null,
): DataSource {
  if (kind === "memory")
    return new MemoryDataSource();

  return new HttpDataSource(getActor);
}
