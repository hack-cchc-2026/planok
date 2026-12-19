import type { WorkItemStatus } from "@/types";

import type { ZoneTone } from "./zone-tone";

export function calculateZoneTone(statuses: WorkItemStatus[]): ZoneTone {
  if (statuses.includes("atrasada"))
    return "red";

  if (statuses.includes("observada") || statuses.includes("en_revision"))
    return "amber";

  if (statuses.includes("cumplida"))
    return "green";

  return "gray";
}
