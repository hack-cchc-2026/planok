"use client";

import { useCallback } from "react";

import { useDataSource } from "@/shared/lib/data-source";
import { useAsyncData } from "@/shared/lib/hooks";
import type { Dashboard, ProjectOverview } from "@/types";

interface DashboardData {
  overview: ProjectOverview;
  dashboard: Dashboard;
}

export function useDashboardData() {
  const dataSource = useDataSource();

  const loadDashboardData = useCallback(async (): Promise<DashboardData> => {
    const [overview, dashboard] = await Promise.all([
      dataSource.getProjectOverview(),
      dataSource.getDashboard(),
    ]);

    return { overview, dashboard };
  }, [dataSource]);

  return useAsyncData(loadDashboardData);
}
