import { Card, CardHeader } from "@/shared/ui";
import type { ProjectOverview, WorkItemStatus } from "@/types";

import { FloorPlanCanvas } from "./FloorPlanCanvas";

interface PlanMapViewProps {
  overview: ProjectOverview;
  statuses: Record<string, WorkItemStatus>;
  visibleWorkItemIds: ReadonlySet<string> | null;
  selectedZoneId: string | null;
  selectedWorkItemId: string | null;
  onSelectZone: (zoneId: string) => void;
  onSelectWorkItem: (workItemId: string) => void;
}

export function PlanMapView({
  overview,
  statuses,
  visibleWorkItemIds,
  selectedZoneId,
  selectedWorkItemId,
  onSelectZone,
  onSelectWorkItem,
}: PlanMapViewProps) {
  return (
    <div className="flex min-w-0 flex-col pb-6">
      <Card className="min-w-0">
        <CardHeader
          title="Planta general"
          description={`${overview.workItems.length} partidas en ${overview.zones.length} recintos`}
        />

        <div className="min-w-0 p-3 pt-2 md:p-4 md:pt-2">
          <FloorPlanCanvas
            zones={overview.zones}
            workItems={overview.workItems}
            statuses={statuses}
            selectedZoneId={selectedZoneId}
            selectedWorkItemId={selectedWorkItemId}
            visibleWorkItemIds={visibleWorkItemIds}
            onSelectZone={onSelectZone}
            onSelectWorkItem={onSelectWorkItem}
          />
        </div>
      </Card>
    </div>
  );
}
