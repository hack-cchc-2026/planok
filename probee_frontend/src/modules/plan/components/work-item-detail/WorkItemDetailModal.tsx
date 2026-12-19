"use client";

import { Camera, CalendarDays, ClipboardList, MapPinned, Weight } from "lucide-react";
import Link from "next/link";

import { formatShortDate } from "@/shared/lib/format";
import { useSession } from "@/shared/lib/session";
import { cn } from "@/shared/lib/utils";
import { EmptyState, Modal, StatusChip } from "@/shared/ui";
import type { Evidence, Geofence, WorkItem, WorkItemStatus, Zone } from "@/types";

import { describeDueDate } from "../../lib";
import { CriteriaList } from "./CriteriaList";
import { EvidenceCard } from "./EvidenceCard";

interface WorkItemDetailModalProps {
  workItem: WorkItem | null;
  status: WorkItemStatus;
  zone: Zone | undefined;
  evidences: Evidence[];
  geofence: Geofence;
  simulatedToday: string;
  onClose: () => void;
}

export function WorkItemDetailModal({
  workItem,
  status,
  zone,
  evidences,
  geofence,
  simulatedToday,
  onClose,
}: WorkItemDetailModalProps) {
  const { actor } = useSession();
  if (!workItem) {
    return (
      <Modal isOpen={false} title="" onClose={onClose}>
        {null}
      </Modal>
    );
  }

  const due = describeDueDate(workItem.plannedDate, simulatedToday);
  const isOverdue = due.isOverdue && status !== "cumplida";
  const sortedEvidences = [...evidences].sort((first, second) =>
    second.registeredAt.localeCompare(first.registeredAt),
  );
  const latestEvidence = sortedEvidences[0];

  return (
    <Modal
      isOpen
      title={workItem.name}
      description={`${workItem.id} · ${zone?.name ?? "Sin recinto"}`}
      headerExtra={<StatusChip status={status} className="mt-1 w-fit" />}
      onClose={onClose}
    >
      <div className="flex flex-col gap-6">
        {actor?.role === "auditor" && (
          <Link
            href={`/audit?workItem=${workItem.id}`}
            className="inline-flex min-h-12 w-full items-center justify-center gap-2 rounded-xl bg-brand-600 px-5 text-base font-semibold text-white shadow-button-brand hover:bg-brand-700 md:min-h-11 md:w-fit md:text-sm"
          >
            <Camera className="h-5 w-5" aria-hidden />
            Auditar
          </Link>
        )}
        <dl className="grid grid-cols-1 gap-3 sm:grid-cols-3">
          <div className="flex flex-col gap-1 rounded-xl bg-canvas p-3">
            <dt className="flex items-center gap-1.5 text-sm text-content-muted">
              <CalendarDays className="h-4 w-4" aria-hidden />
              Fecha del plan
            </dt>
            <dd className={cn("text-sm font-semibold", isOverdue ? "text-red-700" : "text-content-strong")}>
              {`${formatShortDate(workItem.plannedDate)} · ${status === "cumplida" ? "Entregada" : due.label}`}
            </dd>
          </div>

          <div className="flex flex-col gap-1 rounded-xl bg-canvas p-3">
            <dt className="flex items-center gap-1.5 text-sm text-content-muted">
              <Weight className="h-4 w-4" aria-hidden />
              Peso en el avance
            </dt>
            <dd className="tabular text-sm font-semibold text-content-strong">{`${workItem.weightPct} %`}</dd>
          </div>

          <div className="flex flex-col gap-1 rounded-xl bg-canvas p-3">
            <dt className="flex items-center gap-1.5 text-sm text-content-muted">
              <MapPinned className="h-4 w-4" aria-hidden />
              Recinto
            </dt>
            <dd className="text-sm font-semibold text-content-strong">{zone?.name ?? "—"}</dd>
          </div>
        </dl>

        <section aria-labelledby="criteria-title" className="flex flex-col gap-3">
          <h3 id="criteria-title" className="text-sm font-semibold text-content-strong">
            Criterios de calidad
          </h3>

          <CriteriaList
            criteria={workItem.criteria}
            criteriaMet={latestEvidence ? latestEvidence.criteriaMet : null}
          />
        </section>

        <section aria-labelledby="evidence-title" className="flex flex-col gap-3">
          <h3 id="evidence-title" className="text-sm font-semibold text-content-strong">
            {`Evidencia (${sortedEvidences.length})`}
          </h3>

          {sortedEvidences.length === 0
            ? (
                <div className="rounded-2xl border border-dashed border-line/20">
                  <EmptyState
                    icon={ClipboardList}
                    title="Aún no hay evidencia"
                    message="Cuando un auditor registre fotos de esta partida, las verás aquí."
                  />
                </div>
              )
            : sortedEvidences.map((evidence) => (
                <EvidenceCard
                  key={evidence.id}
                  evidence={evidence}
                  geofence={geofence}
                  workItemName={workItem.name}
                />
              ))}
        </section>
      </div>
    </Modal>
  );
}
