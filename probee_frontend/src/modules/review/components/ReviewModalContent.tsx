"use client";

import {
  EVIDENCE_STATUS_LABELS,
  EVIDENCE_STATUS_TONES,
  RESULT_LABELS,
} from "@/shared/lib/constants";
import { Badge, Modal } from "@/shared/ui";
import type { Evidence, Geofence, WorkItem, Zone } from "@/types";
import { useReviewDecision } from "../hooks";
import { ReviewEvidenceBody } from "./ReviewEvidenceBody";
import { ReviewFooter } from "./ReviewFooter";

export interface ReviewModalContentProps {
  isOpen: boolean;
  evidence: Evidence;
  workItem: WorkItem;
  zone: Zone | undefined;
  geofence: Geofence;
  /** El proyecto paga por avance parcial: al confirmar se puede anotar el % de la partida. */
  asksProgress?: boolean;
  onClose: () => void;
}

export function ReviewModalContent({
  isOpen,
  evidence,
  workItem,
  zone,
  geofence,
  asksProgress = false,
  onClose,
}: ReviewModalContentProps) {
  const decision = useReviewDecision(evidence, asksProgress);

  return (
    <Modal
      isOpen={isOpen}
      title={workItem.name}
      description={`${workItem.id} · ${zone?.name ?? "Sin recinto"}`}
      headerExtra={(
        <div className="mt-1 flex items-center gap-2">
          <Badge tone="neutral">{RESULT_LABELS[decision.evidence.result]}</Badge>
          <Badge tone={EVIDENCE_STATUS_TONES[decision.evidence.status]}>
            {EVIDENCE_STATUS_LABELS[decision.evidence.status]}
          </Badge>
        </div>
      )}
      onClose={onClose}
      footer={<ReviewFooter decision={decision} />}
    >
      <ReviewEvidenceBody evidence={decision.evidence} workItem={workItem} geofence={geofence} />
    </Modal>
  );
}
