"use client";

import dynamic from "next/dynamic";

import { Skeleton } from "@/shared/ui";

export const SheetPlan3DLoader = dynamic(
  () => import("./SheetPlan3D").then((module) => module.SheetPlan3D),
  {
    ssr: false,
    loading: () => (
      <div role="status" aria-label="Cargando el modelo 3D" className="rounded-2xl border border-line/[0.08] bg-surface p-3">
        <Skeleton className="h-[420px] w-full xl:h-[70vh]" />
      </div>
    ),
  },
);
