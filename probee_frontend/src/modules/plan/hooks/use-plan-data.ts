"use client";

import { useCallback } from "react";

import { useDataSource } from "@/shared/lib/data-source";
import { useAsyncData } from "@/shared/lib/hooks";
import type { Dashboard, Evidence, PlanSheet, ProjectOverview } from "@/types";

interface PlanData {
  overview: ProjectOverview;
  dashboard: Dashboard;
  evidences: Evidence[];
  /** Láminas del proyecto; el auditorio de ejemplo no tiene y usa su propio dibujo. */
  sheets: PlanSheet[];
}

export function usePlanData() {
  const dataSource = useDataSource();

  const loadPlanData = useCallback(async (): Promise<PlanData> => {
    const [overview, dashboard, evidences, sheets] = await Promise.all([
      dataSource.getProjectOverview(),
      dataSource.getDashboard(),
      dataSource.listEvidences(),
      dataSource.listSheets(),
    ]);

    return { overview, dashboard, evidences, sheets };
  }, [dataSource]);

  return useAsyncData(loadPlanData);
}
