import { Suspense } from "react";

import { ProjectPeopleView } from "@/modules/project-people/components/ProjectPeopleView";
import { PageSkeleton } from "@/shared/ui";

export default function ProjectPeoplePage() {
  return (
    <Suspense fallback={<PageSkeleton />}>
      <ProjectPeopleView />
    </Suspense>
  );
}
