"use client";

import { FolderOpen } from "lucide-react";
import { useMemo, useState } from "react";

import { EmptyState, ErrorState, PageSkeleton } from "@/shared/ui";

import { useDashboardData } from "../hooks";
import { buildFindings, calculateZoneProgress, filterLateWorkItems } from "../lib";
import { FindingsCard } from "./FindingsCard";
import { LateWorkItemsCard } from "./LateWorkItemsCard";
import { ActualProgressCard } from "./ActualProgressCard";
import { DelayCard } from "./DelayCard";
import { DeviationCard } from "./DeviationCard";
import { ProgressCurveChart } from "./ProgressCurveChart";
import { StatusDonutCard } from "./StatusDonutCard";
import { ZoneProgressCard } from "./ZoneProgressCard";

export function DashboardView() {
  const { data, error, errorStatus, isLoading, reload } = useDashboardData();
  const [selectedZoneId, setSelectedZoneId] = useState<string | null>(null);

  const zoneProgress = useMemo(() => {
    if (!data)
      return [];

    return calculateZoneProgress(
      data.overview.zones,
      data.overview.workItems,
      data.dashboard.statuses,
      data.overview.project.simulatedToday,
    );
  }, [data]);

  const findings = useMemo(() => {
    if (!data)
      return [];

    return buildFindings(data.evidences, data.overview.workItems, data.dashboard);
  }, [data]);

  if (isLoading)
    return <PageSkeleton />;

  if (errorStatus === 404) {
    return (
      <EmptyState
        icon={FolderOpen}
        title="Todavía no hay un proyecto"
        message="Cuando tu organización cargue su proyecto, el avance aparecerá aquí."
      />
    );
  }

  if (error)
    return <ErrorState message={error} onRetry={reload} />;

  if (!data)
    return null;

  const { overview, dashboard } = data;
  const lateWorkItems = filterLateWorkItems(dashboard.lateWorkItems, selectedZoneId);

  return (
    <div className="flex w-full flex-col gap-6 px-4 py-4 md:px-6 md:py-6">

      <div className="grid gap-6 md:grid-cols-3">
        <ActualProgressCard dashboard={dashboard} />
        <DeviationCard dashboard={dashboard} />
        <DelayCard dashboard={dashboard} />
      </div>
      <div className="grid gap-6 xl:grid-cols-3">
        <div className="min-w-0 xl:col-span-2">
          <ProgressCurveChart curve={dashboard.curve} today={overview.project.simulatedToday} />
        </div>
        <StatusDonutCard statuses={dashboard.statuses} />
      </div>
      <div className="grid gap-6 md:grid-cols-2 xl:grid-cols-3">
        <ZoneProgressCard zoneProgress={zoneProgress} />
        <FindingsCard findings={findings} />
        <LateWorkItemsCard
          lateWorkItems={lateWorkItems}
          statusNotes={dashboard.statusNotes}
          zones={overview.zones}
          selectedZoneId={selectedZoneId}
          onZoneChange={setSelectedZoneId}
        />
      </div>
    </div>
  );
}
