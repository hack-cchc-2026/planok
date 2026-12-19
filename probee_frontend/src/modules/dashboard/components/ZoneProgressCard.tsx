import { formatDecimal } from "@/shared/lib/format";
import { Card, CardHeader, ProgressBar } from "@/shared/ui";

import type { ZoneProgress } from "../lib";

interface ZoneProgressCardProps {
  zoneProgress: ZoneProgress[];
}

export function ZoneProgressCard({ zoneProgress }: ZoneProgressCardProps) {
  return (
    <Card className="flex flex-col">
      <CardHeader title="Avance por recinto" description="La marca oscura indica el plan a hoy." />

      <ul className="flex flex-col gap-5 p-5 pt-4">
        {zoneProgress.map((zone) => (
          <li key={zone.zoneId} className="flex flex-col gap-2">
            <div className="flex items-baseline justify-between gap-3">
              <span className="text-sm font-medium text-content-strong">{zone.name}</span>
              <span className="tabular text-sm text-content-muted">
                <span className="font-semibold text-content-strong">{`${formatDecimal(zone.actualPct)} %`}</span>
                {` de ${formatDecimal(zone.plannedPct)} % previsto`}
              </span>
            </div>

            <ProgressBar
              value={zone.actualPct}
              plannedValue={zone.plannedPct}
              label={`Avance de ${zone.name}`}
              tone={zone.lateCount > 0 ? "danger" : "brand"}
            />
          </li>
        ))}
      </ul>
    </Card>
  );
}
