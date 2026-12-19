"use client";

import { Camera, CalendarDays, ClipboardList, MapPinned, Weight } from "lucide-react";
import Link from "next/link";
import { useRef } from "react";

import { formatShortDate } from "@/shared/lib/format";
import { hasPermission } from "@/shared/lib/permissions";
import { useSession } from "@/shared/lib/session";
import { cn } from "@/shared/lib/utils";
import { Button, EmptyState, Modal, StatusChip } from "@/shared/ui";
import { CriteriaList } from "@/shared/ui/evidence";
import type { Evidence, Geofence, WorkItem, WorkItemStatus, WorkItemStatusNote, Zone } from "@/types";

import { describeDueDate } from "../../lib";
import { EvidenceCard } from "./EvidenceCard";

interface WorkItemDetailContentProps {
  isOpen: boolean;
  workItem: WorkItem;
  status: WorkItemStatus;
  statusNotes?: readonly WorkItemStatusNote[];
  zone: Zone | undefined;
  evidences: Evidence[];
  geofence: Geofence;
  simulatedToday: string;
  onClose: () => void;
}

interface WorkItemDetailModalProps extends Omit<WorkItemDetailContentProps, "isOpen" | "workItem"> {
  workItem: WorkItem | null;
}

function WorkItemDetailContent({
  isOpen,
  workItem,
  status,
  statusNotes,
  zone,
  evidences,
  geofence,
  simulatedToday,
  onClose,
}: WorkItemDetailContentProps) {
  const { user } = useSession();

  const due = describeDueDate(workItem.plannedDate, simulatedToday);
  const isOverdue = due.isOverdue && status !== "cumplida";
  const sortedEvidences = [...evidences].sort((first, second) =>
    second.registeredAt.localeCompare(first.registeredAt),
  );
  const latestEvidence = sortedEvidences[0];

  return (
    <Modal
      isOpen={isOpen}
      title={workItem.name}
      description={`${workItem.id} · ${zone?.name ?? "Sin recinto"}`}
      headerExtra={<StatusChip status={status} notes={statusNotes} className="mt-1 w-fit" />}
      onClose={onClose}
      footer={(
        <div className="flex items-center justify-end gap-3">
          <Button variant="secondary" onClick={onClose}>
            Cerrar
          </Button>
          {hasPermission(user?.permissions, "evidence", "write") && (
            <Link
              href={`/audit?workItem=${workItem.id}`}
              className="inline-flex min-h-12 items-center justify-center gap-2 rounded-xl bg-brand-600 px-5 text-base font-semibold text-white shadow-button-brand hover:bg-brand-700 md:min-h-11 md:text-sm"
            >
              <Camera className="h-5 w-5" aria-hidden />
              Auditar
            </Link>
          )}
        </div>
      )}
    >
      <div className="flex flex-col gap-6">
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

export function WorkItemDetailModal({ workItem, ...contentProps }: WorkItemDetailModalProps) {
  const snapshotRef = useRef<WorkItemDetailContentProps | null>(null);

  if (workItem)
    snapshotRef.current = { ...contentProps, workItem, isOpen: true };

  if (!snapshotRef.current)
    return null;

  return (
    <WorkItemDetailContent
      {...snapshotRef.current}
      isOpen={workItem !== null}
      onClose={contentProps.onClose}
    />
  );
}
