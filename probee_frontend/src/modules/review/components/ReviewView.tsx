"use client";

import { ClipboardCheck } from "lucide-react";
import { usePathname, useRouter, useSearchParams } from "next/navigation";
import { hasPermission } from "@/shared/lib/permissions";
import { useSession } from "@/shared/lib/session";
import { EmptyState, ErrorState, PageSkeleton } from "@/shared/ui";
import { useReviewData } from "../hooks";
import { ReviewList } from "./ReviewList";
import { ReviewModal } from "./ReviewModal";

const EVIDENCE_PARAM = "evidence";

export function ReviewView() {
  const { user } = useSession();
  const router = useRouter();
  const pathname = usePathname();
  const searchParams = useSearchParams();
  const { data, error, reload } = useReviewData();
  const selectedId = searchParams.get(EVIDENCE_PARAM);

  if (user && !hasPermission(user.permissions, "review", "approve")) {
    return (
      <EmptyState
        icon={ClipboardCheck}
        title="Sin permiso para revisar"
        message="Revisar evidencia requiere el permiso «Revisión: confirmar o rechazar evidencias»."
      />
    );
  }

  if (!data) {
    return error
      ? <ErrorState message={error} onRetry={reload} />
      : <PageSkeleton />;
  }

  const { overview, evidences } = data;
  const selectedEvidence = evidences.find((evidence) => evidence.id === selectedId) ?? null;
  const selectedWorkItem = overview.workItems.find(
    (workItem) => workItem.id === selectedEvidence?.workItemId,
  );

  function selectEvidence(evidenceId: string | null) {
    router.replace(evidenceId ? `${pathname}?${EVIDENCE_PARAM}=${evidenceId}` : pathname);
  }

  return (
    <div className="flex w-full flex-col px-4 pb-6 pt-4 md:px-6">
      <ReviewList
        zones={overview.zones}
        workItems={overview.workItems}
        evidences={evidences}
        onSelect={selectEvidence}
      />

      <ReviewModal
        evidence={selectedEvidence}
        workItem={selectedWorkItem}
        zone={overview.zones.find((zone) => zone.id === selectedWorkItem?.zoneId)}
        geofence={overview.project.geofence}
        asksProgress={overview.project.paymentMode === "parcial"}
        onClose={() => selectEvidence(null)}
      />
    </div>
  );
}
