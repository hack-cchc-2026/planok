"use client";

import { Camera } from "lucide-react";
import { usePathname, useRouter, useSearchParams } from "next/navigation";

import { useSession } from "@/shared/lib/session";
import { EmptyState, ErrorState, PageSkeleton } from "@/shared/ui";

import { useAuditData } from "../hooks";
import { AuditModal } from "./AuditModal";
import { WorkItemPicker } from "./WorkItemPicker";

const WORK_ITEM_PARAM = "workItem";

export function AuditView() {
  const { actor } = useSession();
  const router = useRouter();
  const pathname = usePathname();
  const searchParams = useSearchParams();
  const { data, error, reload } = useAuditData();
  const selectedId = searchParams.get(WORK_ITEM_PARAM);

  if (actor && actor.role !== "auditor") {
    return (
      <EmptyState
        icon={Camera}
        title="Solo para auditores"
        message="Registrar evidencia está disponible para el rol Auditor."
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
        onSelect={selectWorkItem}
      />
      <AuditModal
        workItem={selectedWorkItem}
        zone={overview.zones.find((zone) => zone.id === selectedWorkItem?.zoneId)}
        status={selectedWorkItem ? dashboard.statuses[selectedWorkItem.id] ?? "pendiente" : "pendiente"}
        onClose={() => selectWorkItem(null)}
      />
    </div>
  );
}
