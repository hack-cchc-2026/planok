"use client";

import { useCallback } from "react";

import { useDataSource } from "@/shared/lib/data-source";
import { useAsyncData } from "@/shared/lib/hooks";

/** Todas las propuestas del proyecto elegido; se filtran en pantalla y se recargan solas tras un cambio. */
export function useCriteriaProposals() {
  const dataSource = useDataSource();
  const load = useCallback(() => dataSource.listCriteriaProposals(), [dataSource]);

  return useAsyncData(load);
}
