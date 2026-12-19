import { MapPin, MessageSquareText, ShieldAlert, UserRound } from "lucide-react";

import {
  EVIDENCE_STATUS_LABELS,
  FLAG_DESCRIPTIONS,
  FLAG_LABELS,
  RESULT_LABELS,
  type StatusTone,
} from "@/shared/lib/constants";
import { formatDateTime } from "@/shared/lib/format";
import { calculateDistanceMeters, formatDistance } from "@/shared/lib/geo";
import { Badge } from "@/shared/ui";
import type { Evidence, EvidenceStatus, Geofence } from "@/types";

import { EvidencePhoto } from "./EvidencePhoto";

const STATUS_TONES: Record<EvidenceStatus, StatusTone> = {
  pendiente: "warning",
  verificada: "success",
  rechazada: "danger",
};

interface EvidenceCardProps {
  evidence: Evidence;
  geofence: Geofence;
  workItemName: string;
}

export function EvidenceCard({ evidence, geofence, workItemName }: EvidenceCardProps) {
  const reviewLine = evidence.reviewedBy && evidence.reviewedAt
    ? `${EVIDENCE_STATUS_LABELS[evidence.status]} por ${evidence.reviewedBy} · ${formatDateTime(evidence.reviewedAt)}`
    : null;

  return (
    <article className="flex flex-col gap-4 rounded-2xl border border-line/10 bg-canvas/60 p-4">
      <header className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2 text-sm">
          <UserRound className="h-4 w-4 text-content-muted" aria-hidden />
          <span className="font-semibold text-content-strong">{evidence.auditor}</span>
          <span className="text-content-muted">{`· ${formatDateTime(evidence.registeredAt)}`}</span>
        </div>

        <div className="flex items-center gap-2">
          <Badge tone="neutral">{RESULT_LABELS[evidence.result]}</Badge>
          <Badge tone={STATUS_TONES[evidence.status]}>{EVIDENCE_STATUS_LABELS[evidence.status]}</Badge>
        </div>
      </header>

      <ul className="grid grid-cols-1 gap-3 sm:grid-cols-2">
        {evidence.photos.map((photo, index) => {
          const distance = photo.lat !== null && photo.lon !== null
            ? calculateDistanceMeters(geofence.lat, geofence.lon, photo.lat, photo.lon)
            : null;

          return (
            <li key={`${photo.hash}-${index}`} className="flex flex-col gap-2">
              <EvidencePhoto
                url={photo.url}
                alt={`Foto ${index + 1} de la evidencia de ${workItemName}`}
              />

              <div className="flex flex-col gap-0.5 text-sm text-content-muted">
                <p>{`Tomada: ${formatDateTime(photo.capturedAt)}`}</p>

                <p className="flex items-center gap-1.5">
                  <MapPin className="h-4 w-4 shrink-0" aria-hidden />
                  {distance === null
                    ? "Sin ubicación"
                    : `A ${formatDistance(distance)} del centro de la obra`}
                </p>
              </div>
            </li>
          );
        })}
      </ul>

      {evidence.flags.length > 0 && (
        <ul className="flex flex-col gap-2">
          {evidence.flags.map((flag) => (
            <li
              key={flag}
              className="flex items-start gap-2.5 rounded-xl bg-red-50 p-3 text-sm ring-1 ring-inset ring-red-600/20"
            >
              <ShieldAlert className="mt-0.5 h-[18px] w-[18px] shrink-0 text-red-700" aria-hidden />

              <div className="flex flex-col">
                <p className="font-semibold text-red-900">{FLAG_LABELS[flag]}</p>
                <p className="text-red-800">{FLAG_DESCRIPTIONS[flag]}</p>
              </div>
            </li>
          ))}
        </ul>
      )}

      {evidence.comment && (
        <p className="flex items-start gap-2 text-sm text-content">
          <MessageSquareText className="mt-0.5 h-4 w-4 shrink-0 text-content-muted" aria-hidden />
          {evidence.comment}
        </p>
      )}

      {reviewLine && <p className="text-sm text-content-muted">{reviewLine}</p>}

      {evidence.rejectionReason && (
        <p className="text-sm text-red-800">{`Motivo del rechazo: ${evidence.rejectionReason}`}</p>
      )}
    </article>
  );
}
