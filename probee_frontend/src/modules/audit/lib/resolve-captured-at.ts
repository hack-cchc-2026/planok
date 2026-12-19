import { EARLIEST_PLAUSIBLE_CAPTURE } from "./audit-constants";

export function resolveCapturedAt(lastModified: number, now: Date): string {
  const isPlausible = Number.isFinite(lastModified)
    && lastModified > EARLIEST_PLAUSIBLE_CAPTURE
    && lastModified <= now.getTime();

  return new Date(isPlausible ? lastModified : now.getTime()).toISOString();
}
