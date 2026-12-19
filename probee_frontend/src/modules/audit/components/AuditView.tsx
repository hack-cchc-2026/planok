"use client";

import { Camera } from "lucide-react";
import { usePathname, useRouter, useSearchParams } from "next/navigation";
import { useState } from "react";

import { useSession } from "@/shared/lib/session";
import { EmptyState, ErrorState, PageHeader, PageSkeleton } from "@/shared/ui";
import type { Evidence } from "@/types";

import { useAuditData } from "../hooks";
import { AuditConfirmation } from "./AuditConfirmation";
import { AuditForm } from "./AuditForm";
import { WorkItemPicker } from "./WorkItemPicker";

const WORK_ITEM_PARAM = "workItem";

export function AuditView() {
  const { actor } = useSession();
  const router = useRouter();
  const pathname = usePathname();
  const searchParams = useSearchParams();
  const { data, error, reload } = useAuditData();
  const [saved, setSaved] = useState<{ evidence: Evidence; workItemName: string } | null>(null);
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
  const workItem = overview.workItems.find((item) => item.id === selectedId);

  function selectWorkItem(workItemId: string | null) {
    router.replace(workItemId ? `${pathname}?${WORK_ITEM_PARAM}=${workItemId}` : pathname);
  }

  return (
    <div className="mx-auto flex w-full max-w-2xl flex-col gap-6 px-4 py-6 md:px-6">
      <PageHeader
        title="Auditar"
        description={workItem ? "Registra la evidencia de la partida." : "Elige la partida que vas a registrar."}
      />
      {saved
        ? (
            <AuditConfirmation
              evidence={saved.evidence}
              workItemName={saved.workItemName}
              onRegisterAnother={() => {
                setSaved(null);
                selectWorkItem(null);
              }}
            />
          )
        : workItem
          ? (
              <AuditForm
                key={workItem.id}
                workItem={workItem}
                zone={overview.zones.find((zone) => zone.id === workItem.zoneId)}
                status={dashboard.statuses[workItem.id] ?? "pendiente"}
                onChangeWorkItem={() => selectWorkItem(null)}
                onSaved={(evidence) => setSaved({ evidence, workItemName: workItem.name })}
              />
            )
          : (
              <WorkItemPicker
                zones={overview.zones}
                workItems={overview.workItems}
                statuses={dashboard.statuses}
                onSelect={selectWorkItem}
              />
            )}
    </div>
  );
}
