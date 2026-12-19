"use client";

import { Camera } from "lucide-react";
import { usePathname, useRouter, useSearchParams } from "next/navigation";

import { hasPermission } from "@/shared/lib/permissions";
import { useSession } from "@/shared/lib/session";
import { EmptyState, ErrorState, PageSkeleton } from "@/shared/ui";

import { useAuditData } from "../hooks";
import { AuditModal } from "./AuditModal";
import { WorkItemPicker } from "./WorkItemPicker";

const WORK_ITEM_PARAM = "workItem";

export function AuditView() {
  const { user } = useSession();
  const router = useRouter();
  const pathname = usePathname();
  const searchParams = useSearchParams();
  const { data, error, reload } = useAuditData();
  const selectedId = searchParams.get(WORK_ITEM_PARAM);

  if (user && !hasPermission(user.permissions, "evidence", "write")) {
    return (
      <EmptyState
        icon={Camera}
        title="Sin permiso para auditar"
        message="Registrar evidencia requiere el permiso «Auditar: registrar evidencias»."
      />
    );
  }

  if (!data) {
    return error
      ? <ErrorState message={error} onRetry={reload} />
      : <PageSkeleton />;
  }

  const { overview, dashboard } = data;
  const selectedWorkItem = overview.workItems.find((item) => item.id === selectedId) ?? null;

  function selectWorkItem(workItemId: string | null) {
    router.replace(workItemId ? `${pathname}?${WORK_ITEM_PARAM}=${workItemId}` : pathname);
  }

  return (
    <div className="flex w-full flex-col px-4 pb-6 pt-4 md:px-6">
      <WorkItemPicker
        zones={overview.zones}
        workItems={overview.workItems}
        statuses={dashboard.statuses}
        statusNotes={dashboard.statusNotes}
        onSelect={selectWorkItem}
      />
      <AuditModal
        workItem={selectedWorkItem}
        zone={overview.zones.find((zone) => zone.id === selectedWorkItem?.zoneId)}
        status={selectedWorkItem ? dashboard.statuses[selectedWorkItem.id] ?? "pendiente" : "pendiente"}
        statusNotes={selectedWorkItem ? dashboard.statusNotes[selectedWorkItem.id] : undefined}
        asksProgress={overview.project.paymentMode === "parcial"}
        onClose={() => selectWorkItem(null)}
      />
    </div>
  );
}
