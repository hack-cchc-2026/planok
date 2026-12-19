"use client";

import { FileText } from "lucide-react";

import { useSession } from "@/shared/lib/session";
import { EmptyState } from "@/shared/ui";

import { ReportContent } from "./ReportContent";

export function ReportView() {
  const { actor } = useSession();

  if (actor && actor.role === "auditor") {
    return (
      <EmptyState
        icon={FileText}
        title="Solo para mandantes y revisores"
        message="El informe está disponible para los roles Mandante y Revisor."
      />
    );
  }

  return <ReportContent />;
}
