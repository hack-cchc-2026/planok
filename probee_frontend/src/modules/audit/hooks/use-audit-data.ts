"use client";

import { useCallback } from "react";

import { useDataSource } from "@/shared/lib/data-source";
import { useAsyncData } from "@/shared/lib/hooks";
import type { Dashboard, ProjectOverview } from "@/types";

interface AuditData {
  overview: ProjectOverview;
  dashboard: Dashboard;
}

export function useAuditData() {
  const dataSource = useDataSource();

  const loadAuditData = useCallback(async (): Promise<AuditData> => {
    const [overview, dashboard] = await Promise.all([
      dataSource.getProjectOverview(),
      dataSource.getDashboard(),
    ]);

    return { overview, dashboard };
  }, [dataSource]);

  return useAsyncData(loadAuditData);
}
