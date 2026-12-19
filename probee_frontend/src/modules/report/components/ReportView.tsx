"use client";

import { FileText } from "lucide-react";

import { hasPermission } from "@/shared/lib/permissions";
import { useSession } from "@/shared/lib/session";
import { EmptyState } from "@/shared/ui";

import { ReportContent } from "./ReportContent";

export function ReportView() {
  const { user } = useSession();

  if (user && !hasPermission(user.permissions, "report", "read")) {
    return (
      <EmptyState
        icon={FileText}
        title="Sin permiso para el informe"
        message="El informe requiere el permiso «Informe: ver»."
      />
    );
  }

  return <ReportContent />;
}
