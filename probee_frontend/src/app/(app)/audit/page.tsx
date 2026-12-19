import { Suspense } from "react";

import { AuditView } from "@/modules/audit/components";
import { PageSkeleton } from "@/shared/ui";

export default function AuditPage() {
  return (
    <Suspense fallback={<PageSkeleton />}>
      <AuditView />
    </Suspense>
  );
}
