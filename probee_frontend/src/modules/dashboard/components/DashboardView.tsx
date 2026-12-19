"use client";

import { FolderOpen } from "lucide-react";
import { useMemo, useState } from "react";

import { EmptyState, ErrorState, PageHeader, PageSkeleton } from "@/shared/ui";

import { useDashboardData } from "../hooks";
import { buildFindings, calculateZoneProgress, filterLateWorkItems } from "../lib";
import { FindingsCard } from "./FindingsCard";
import { LateWorkItemsCard } from "./LateWorkItemsCard";
import { ProgressCurveChart } from "./ProgressCurveChart";
import { SummaryCard } from "./SummaryCard";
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
    <div className="mx-auto flex max-w-[1400px] flex-col gap-6 p-4 md:p-8">
      <PageHeader
        title="Panel de avance"
        description={`${overview.project.name}. Avance real contra la planificación, con la evidencia que lo respalda.`}
      />

      <SummaryCard dashboard={dashboard} />

      <div className="grid gap-6 xl:grid-cols-[minmax(0,2fr)_minmax(0,1fr)]">
        <ProgressCurveChart curve={dashboard.curve} today={overview.project.simulatedToday} />
        <ZoneProgressCard zoneProgress={zoneProgress} />
      </div>

      <div className="grid gap-6 xl:grid-cols-2">
        <FindingsCard findings={findings} />
        <LateWorkItemsCard
          lateWorkItems={lateWorkItems}
          zones={overview.zones}
          selectedZoneId={selectedZoneId}
          onZoneChange={setSelectedZoneId}
        />
      </div>
    </div>
  );
}
