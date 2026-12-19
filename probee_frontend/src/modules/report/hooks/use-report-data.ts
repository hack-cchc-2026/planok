"use client";

import { useCallback } from "react";

import { useDataSource } from "@/shared/lib/data-source";
import { useAsyncData } from "@/shared/lib/hooks";
import type { Report } from "@/types";

export function useReportData() {
  const dataSource = useDataSource();
  const loadReport = useCallback((): Promise<Report> => dataSource.getReport(), [dataSource]);

  return useAsyncData(loadReport);
}
