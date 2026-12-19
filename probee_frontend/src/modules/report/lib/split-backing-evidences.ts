import type { BackingEvidence } from "@/types";

import { THUMBNAIL_LIMIT } from "./report-constants";

export interface SplitBackingEvidences {
  withThumbnail: BackingEvidence[];
  listed: BackingEvidence[];
}

export function splitBackingEvidences(backingEvidences: BackingEvidence[]): SplitBackingEvidences {
  const newestFirst = [...backingEvidences].sort((first, second) =>
    second.verifiedAt.localeCompare(first.verifiedAt),
  );

  return {
    withThumbnail: newestFirst.slice(0, THUMBNAIL_LIMIT),
    listed: newestFirst.slice(THUMBNAIL_LIMIT),
  };
}
