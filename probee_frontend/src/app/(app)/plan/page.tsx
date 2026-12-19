import { Suspense } from "react";

import { PlanView } from "@/modules/plan/components";
import { PageSkeleton } from "@/shared/ui";

export default function PlanPage() {
  return (
    <Suspense fallback={<PageSkeleton />}>
      <PlanView />
    </Suspense>
  );
}
