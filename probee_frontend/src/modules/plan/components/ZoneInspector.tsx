import { Layers } from "lucide-react";

import { Badge, Card, EmptyState, ProgressBar } from "@/shared/ui";
import type { Evidence, WorkItem, WorkItemStatus, Zone } from "@/types";

import { ZONE_TONE_LABELS, calculateZoneSummary, calculateZoneTone } from "../lib";
import { WorkItemCard } from "./WorkItemCard";

const TONE_BADGE = { red: "danger", amber: "warning", green: "success", gray: "neutral" } as const;

interface ZoneInspectorProps {
  zone: Zone | null;
  workItems: WorkItem[];
  statuses: Record<string, WorkItemStatus>;
  latestEvidences: Record<string, Evidence>;
  simulatedToday: string;
  selectedWorkItemId: string | null;
  onSelectWorkItem: (workItemId: string) => void;
}

export function ZoneInspector({
  zone,
  workItems,
  statuses,
  latestEvidences,
  simulatedToday,
  selectedWorkItemId,
  onSelectWorkItem,
}: ZoneInspectorProps) {
  if (!zone) {
    return (
      <Card>
        <EmptyState
          icon={Layers}
          title="Elige un recinto"
          message="Toca un recinto o un pin en el plano para ver sus partidas, su estado y la evidencia."
        />
      </Card>
    );
  }

  const summary = calculateZoneSummary(workItems, statuses);
  const tone = calculateZoneTone(workItems.map((workItem) => statuses[workItem.id] ?? "pendiente"));

  return (
    <Card className="flex min-w-0 flex-col gap-5 p-5">
      <div className="flex flex-col gap-3">
        <div className="flex items-start justify-between gap-3">
          <div className="flex flex-col gap-0.5">
            <h2 className="text-xl font-semibold tracking-tight text-content-strong">
              {zone.name}
            </h2>
            <p className="text-sm text-content-muted">
              {`${workItems.length} partidas · ${summary.totalWeight} % del avance total`}
            </p>
          </div>

          <Badge tone={TONE_BADGE[tone]}>{ZONE_TONE_LABELS[tone]}</Badge>
        </div>

        <div className="flex flex-col gap-1.5">
          <div className="flex items-baseline justify-between text-sm">
            <span className="text-content-muted">Avance del recinto</span>
            <span className="tabular font-semibold text-content-strong">
              {`${summary.completedWeight} de ${summary.totalWeight} puntos`}
            </span>
          </div>

          <ProgressBar
            value={summary.completionPct}
            label={`Avance de ${zone.name}`}
            tone={summary.counts.atrasada > 0 ? "danger" : "brand"}
          />
        </div>
      </div>

      <ul className="grid gap-3 md:grid-cols-2 2xl:grid-cols-3">
        {workItems.map((workItem) => (
          <WorkItemCard
            key={workItem.id}
            workItem={workItem}
            status={statuses[workItem.id] ?? "pendiente"}
            evidence={latestEvidences[workItem.id]}
            simulatedToday={simulatedToday}
            isSelected={workItem.id === selectedWorkItemId}
            onSelect={onSelectWorkItem}
          />
        ))}
      </ul>
    </Card>
  );
}
