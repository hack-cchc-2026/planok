import { Suspense } from "react";

import { ProjectImportView } from "@/modules/project-import/components";
import { PageSkeleton } from "@/shared/ui";

export default function ProjectImportPage() {
  return (
    <Suspense fallback={<PageSkeleton />}>
      <ProjectImportView />
    </Suspense>
  );
}
