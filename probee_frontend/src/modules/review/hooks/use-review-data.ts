"use client";

import { useCallback } from "react";
import { useDataSource } from "@/shared/lib/data-source";
import { useAsyncData } from "@/shared/lib/hooks";
import type { Evidence, ProjectOverview } from "@/types";

interface ReviewData {
  overview: ProjectOverview;
  evidences: Evidence[];
}

export function useReviewData() {
  const dataSource = useDataSource();

  const loadReviewData = useCallback(async (): Promise<ReviewData> => {
    const [overview, evidences] = await Promise.all([
      dataSource.getProjectOverview(),
      dataSource.listEvidences(),
    ]);

    return { overview, evidences };
  }, [dataSource]);

  return useAsyncData(loadReviewData);
}
