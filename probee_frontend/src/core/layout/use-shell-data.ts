"use client";

import { useCallback } from "react";

import { useDataSource } from "@/shared/lib/data-source";
import { useAsyncData } from "@/shared/lib/hooks";
import type { Evidence, ProjectOverview } from "@/types";

interface ShellData {
  overview: ProjectOverview;
  evidences: Evidence[];
}

export function useShellData(isEnabled: boolean) {
  const dataSource = useDataSource();

  const loadShellData = useCallback(async (): Promise<ShellData> => {
    const [overview, evidences] = await Promise.all([
      dataSource.getProjectOverview(),
      dataSource.listEvidences(),
    ]);

    return { overview, evidences };
  }, [dataSource]);

  return useAsyncData(loadShellData, isEnabled);
}
