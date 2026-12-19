import type { ReportZone } from "@/types";

import { ZONE_TONE_LABELS } from "./zone-tone-display";

export function describeZoneTone(zone: ReportZone): string {
  const label = ZONE_TONE_LABELS[zone.tone];

  if (zone.lateCount === 0)
    return `· ${label}`;

  return `· ${label}, ${zone.lateCount} atrasada${zone.lateCount === 1 ? "" : "s"}`;
}
