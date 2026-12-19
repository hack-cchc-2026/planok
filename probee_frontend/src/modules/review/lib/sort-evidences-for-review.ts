import type { Evidence } from "@/types";
import type { ReviewSort } from "./review-constants";

export function sortEvidencesForReview(evidences: Evidence[], sort: ReviewSort): Evidence[] {
  return [...evidences].sort((first, second) => {
    if (sort === "flagged_first") {
      const flaggedDifference = Number(second.flags.length > 0) - Number(first.flags.length > 0);

      if (flaggedDifference !== 0)
        return flaggedDifference;
    }

    const registeredComparison = first.registeredAt.localeCompare(second.registeredAt);
    const directionFactor = sort === "newest" ? -1 : 1;

    if (registeredComparison !== 0)
      return registeredComparison * directionFactor;

    return first.id.localeCompare(second.id);
  });
}
