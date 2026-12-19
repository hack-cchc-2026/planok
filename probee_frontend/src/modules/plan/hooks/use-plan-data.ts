"use client";

import { useCallback } from "react";

import { useDataSource } from "@/shared/lib/data-source";
import { useAsyncData } from "@/shared/lib/hooks";
import type { Dashboard, Evidence, ProjectOverview } from "@/types";

interface PlanData {
  overview: ProjectOverview;
  dashboard: Dashboard;
  evidences: Evidence[];
}

export function usePlanData() {
  const dataSource = useDataSource();

  const loadPlanData = useCallback(async (): Promise<PlanData> => {
    const [overview, dashboard, evidences] = await Promise.all([
      dataSource.getProjectOverview(),
      dataSource.getDashboard(),
      dataSource.listEvidences(),
    ]);

    return { overview, dashboard, evidences };
  }, [dataSource]);

  return useAsyncData(loadPlanData);
}
