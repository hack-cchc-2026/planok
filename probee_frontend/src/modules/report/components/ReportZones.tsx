import { ProgressBar } from "@/shared/ui";
import type { ReportZone } from "@/types";

import { describeZoneTone, ZONE_TONE_COLORS } from "../lib";
import { ReportSection } from "./ReportSection";

interface ReportZonesProps {
  zones: ReportZone[];
}

export function ReportZones({ zones }: ReportZonesProps) {
  return (
    <ReportSection title="Avance por recinto" description="La marca oscura indica el plan a la fecha.">
      <ul className="flex flex-col gap-4 print:gap-1.5">
        {zones.map((zone) => (
          <li key={zone.zoneId} className="flex flex-col gap-1.5 print:gap-1">
            <div className="flex items-baseline justify-between gap-3">
              <span className="flex min-w-0 flex-wrap items-center gap-x-2 text-base font-medium text-content-strong print:text-xs md:text-sm">
                <span
                  aria-hidden
                  className="h-2.5 w-2.5 shrink-0 rounded-full"
                  style={{ backgroundColor: ZONE_TONE_COLORS[zone.tone] }}
                />
                {zone.name}
                <span className="font-normal text-content-muted print:text-[11px]">
                  {describeZoneTone(zone)}
                </span>
              </span>
              <span className="tabular shrink-0 text-base text-content-muted print:text-xs md:text-sm">
                <span className="font-semibold text-content-strong">{`${zone.actualPct} %`}</span>
                {` de ${zone.plannedPct} %`}
              </span>
            </div>
            <ProgressBar
              value={zone.actualPct}
              plannedValue={zone.plannedPct}
              label={`Avance de ${zone.name}`}
              tone={zone.lateCount > 0 ? "danger" : "brand"}
              className="print:h-2"
            />
          </li>
        ))}
      </ul>
    </ReportSection>
  );
}
