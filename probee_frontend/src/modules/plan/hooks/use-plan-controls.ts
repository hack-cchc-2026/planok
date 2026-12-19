"use client";

import { useState } from "react";

import type { WorkItemStatus } from "@/types";

import { DEFAULT_PLAN_SORT, type PlanSort, type PlanViewMode } from "../lib";

export function usePlanControls() {
  const [view, setView] = useState<PlanViewMode>("plan");
  const [query, setQuery] = useState("");
  const [zoneId, setZoneId] = useState<string | null>(null);
  const [status, setStatus] = useState<WorkItemStatus | null>(null);
  const [sort, setSort] = useState<PlanSort>(DEFAULT_PLAN_SORT);
  const [isSidebarHidden, setIsSidebarHidden] = useState(false);

  return {
    view,
    setView,
    query,
    setQuery,
    zoneId,
    setZoneId,
    status,
    setStatus,
    sort,
    setSort,
    isSidebarHidden,
    setIsSidebarHidden,
  };
}
