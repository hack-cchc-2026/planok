import { Suspense } from "react";
import { ReviewView } from "@/modules/review/components";
import { PageSkeleton } from "@/shared/ui";

export default function ReviewPage() {
  return (
    <Suspense fallback={<PageSkeleton />}>
      <ReviewView />
    </Suspense>
  );
}
