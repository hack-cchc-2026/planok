import { CalendarClock, MapPinned, UserRound } from "lucide-react";
import {
  EVIDENCE_STATUS_LABELS,
  EVIDENCE_STATUS_TONES,
  FLAG_LABELS,
  RESULT_LABELS,
} from "@/shared/lib/constants";
import { formatDateTime, formatPerson } from "@/shared/lib/format";
import { Badge } from "@/shared/ui";
import { EvidencePhoto } from "@/shared/ui/evidence";
import type { Evidence, WorkItem } from "@/types";

interface ReviewEvidenceCardProps {
  evidence: Evidence;
  workItem: WorkItem | undefined;
  zoneName: string;
  onSelect: (evidenceId: string) => void;
}

export function ReviewEvidenceCard({
  evidence,
  workItem,
  zoneName,
  onSelect,
}: ReviewEvidenceCardProps) {
  const firstPhoto = evidence.photos[0];
  const workItemName = workItem?.name ?? evidence.workItemId;

  return (
    <button
      type="button"
      onClick={() => onSelect(evidence.id)}
      className="flex w-full flex-col gap-3 rounded-2xl border border-line/[0.08] bg-surface p-4 text-left shadow-card outline-none transition-[transform,box-shadow] duration-150 hover:-translate-y-0.5 hover:shadow-raised focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"
    >
      {firstPhoto && (
        <EvidencePhoto url={firstPhoto.url} alt={`Primera foto de la evidencia de ${workItemName}`} />
      )}

      <span className="flex flex-wrap items-center justify-between gap-2">
        <span className="text-base font-semibold text-content-strong">{evidence.workItemId}</span>
        <span className="flex items-center gap-2">
          <Badge tone="neutral">{RESULT_LABELS[evidence.result]}</Badge>
          <Badge tone={EVIDENCE_STATUS_TONES[evidence.status]}>
            {EVIDENCE_STATUS_LABELS[evidence.status]}
          </Badge>
        </span>
      </span>

      <span className="line-clamp-2 text-base font-medium text-content-strong md:text-sm">
        {workItemName}
      </span>

      {evidence.flags.length > 0 && (
        <span className="flex flex-wrap gap-2">
          {evidence.flags.map((flag) => (
            <Badge key={flag} tone="danger">{FLAG_LABELS[flag]}</Badge>
          ))}
        </span>
      )}

      <span className="mt-auto flex flex-wrap items-center gap-x-4 gap-y-1 text-base md:text-sm text-content-muted">
        <span className="flex items-center gap-1.5">
          <MapPinned className="h-4 w-4 shrink-0" aria-hidden />
          {zoneName}
        </span>
        <span className="flex items-center gap-1.5">
          <UserRound className="h-4 w-4 shrink-0" aria-hidden />
          {formatPerson(evidence.auditor, evidence.auditorCompany)}
        </span>
        <span className="flex items-center gap-1.5">
          <CalendarClock className="h-4 w-4 shrink-0" aria-hidden />
          {formatDateTime(evidence.registeredAt)}
        </span>
      </span>
    </button>
  );
}
