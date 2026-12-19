"use client";

import dynamic from "next/dynamic";

import { Skeleton } from "@/shared/ui";

const FloorPlan3D = dynamic(
  () => import("./floor-plan-3d/FloorPlan3D").then((module) => module.FloorPlan3D),
  {
    ssr: false,
    loading: () => (
      <div role="status" aria-label="Cargando el modelo 3D" className="rounded-2xl border border-line/[0.1] p-3">
        <Skeleton className="h-[440px] w-full" />
      </div>
    ),
  },
);

export { FloorPlan3D as FloorPlanCanvas3D };
