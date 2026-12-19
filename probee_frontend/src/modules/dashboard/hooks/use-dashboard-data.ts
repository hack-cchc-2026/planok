"use client";

import { useCallback } from "react";

import { useDataSource } from "@/shared/lib/data-source";
import { useAsyncData } from "@/shared/lib/hooks";
import type { Dashboard, Evidence, ProjectOverview } from "@/types";

interface DashboardData {
  overview: ProjectOverview;
  dashboard: Dashboard;
  evidences: Evidence[];
}

export function useDashboardData() {
  const dataSource = useDataSource();

  const loadDashboardData = useCallback(async (): Promise<DashboardData> => {
    const [overview, dashboard, evidences] = await Promise.all([
      dataSource.getProjectOverview(),
      dataSource.getDashboard(),
      dataSource.listEvidences(),
    ]);

    return { overview, dashboard, evidences };
  }, [dataSource]);

  return useAsyncData(loadDashboardData);
}
