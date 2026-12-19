"use client";

import { useCallback } from "react";

import { useDataSource } from "@/shared/lib/data-source";
import { useAsyncData } from "@/shared/lib/hooks";
import type { Dashboard, ProjectOverview } from "@/types";

interface PlanData {
  overview: ProjectOverview;
  dashboard: Dashboard;
}

export function usePlanData() {
  const dataSource = useDataSource();

  const loadPlanData = useCallback(async (): Promise<PlanData> => {
    const [overview, dashboard] = await Promise.all([
      dataSource.getProjectOverview(),
      dataSource.getDashboard(),
    ]);

    return { overview, dashboard };
  }, [dataSource]);

  return useAsyncData(loadPlanData);
}
