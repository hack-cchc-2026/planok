import { Archive, CalendarDays, CheckCircle2, FileUp, MapPin, MapPinOff, Pencil, Users } from "lucide-react";

import { formatDecimal, formatLongDate } from "@/shared/lib/format";
import { PROJECT_STATUS_LABELS, PROJECT_STATUS_TONES } from "@/shared/lib/project-selection";
import { cn } from "@/shared/lib/utils";
import { Badge, Button, Card, ProgressBar } from "@/shared/ui";
import type { ProjectCard as ProjectCardData, ProjectStatus } from "@/types";

export const EMPTY_PROJECT_MESSAGE
  = "Este proyecto aún no tiene partidas. Cárgalas desde su presupuesto y su Carta Gantt con \"Cargar documentos\".";

interface ProjectCardProps {
  project: ProjectCardData;
  isSelected: boolean;
  isBusy: boolean;
  canEdit: boolean;
  canChangeStatus: boolean;
  /** Quien ve usuarios puede ver las personas del proyecto. */
  canSeePeople?: boolean;
  onOpen: () => void;
  onEdit: () => void;
  onImport: () => void;
  onChangeStatus: (status: ProjectStatus) => void;
  onPeople?: () => void;
}

function formatPercent(value: number): string {
  return `${formatDecimal(value)}%`;
}

export function ProjectCard({
  project,
  isSelected,
  isBusy,
  canEdit,
  canChangeStatus,
  canSeePeople = false,
  onOpen,
  onEdit,
  onImport,
  onChangeStatus,
  onPeople,
}: ProjectCardProps) {
  const hasWorkItems = project.workItemCount > 0;
  // Sin el dato (respuestas antiguas) se asume ubicada, para no bloquear de más.
  const isLocated = project.hasGeofence ?? true;
  const isBehind = project.actualProgress < project.plannedProgress;

  return (
    <Card
      aria-label={project.name}
      role="group"
      className={cn("flex h-full flex-col gap-4 p-5", isSelected && "ring-2 ring-brand-600/40")}
    >
      <div className="flex items-start justify-between gap-3">
        <div className="flex min-w-0 flex-col gap-1">
          <h2 className="truncate text-lg font-semibold text-content-strong">{project.name}</h2>
          {project.address && (
            <p className="flex items-center gap-1.5 text-sm text-content-muted">
              <MapPin className="h-4 w-4 shrink-0" aria-hidden />
              <span className="truncate">{project.address}</span>
            </p>
          )}
          {isLocated
            ? project.geofenceLabel && (
              <p className="text-xs text-content-muted" title={project.geofenceLabel}>
                <span className="line-clamp-2">{`Ubicada en el mapa: ${project.geofenceLabel}`}</span>
              </p>
            )
            : (
                <p role="status" className="flex items-start gap-1.5 rounded-lg bg-amber-50 px-2 py-1 text-sm text-amber-800">
                  <MapPinOff className="mt-0.5 h-4 w-4 shrink-0" aria-hidden />
                  <span>
                    {project.address
                      ? "No encontramos la dirección en el mapa. Edítala con calle, número y comuna."
                      : "Obra sin ubicar: agrega su dirección (calle, número y comuna)."}
                  </span>
                </p>
              )}
        </div>
        <div className="flex shrink-0 items-center gap-2">
          {isSelected && <Badge tone="brand">Abierto</Badge>}
          <Badge tone={PROJECT_STATUS_TONES[project.status]}>{PROJECT_STATUS_LABELS[project.status]}</Badge>
        </div>
      </div>

      {hasWorkItems
        ? (
            <div className="flex flex-col gap-3">
              <div className="flex flex-wrap items-end justify-between gap-2 text-sm">
                <p>
                  <span className="text-content-muted">Avance real </span>
                  <span className="tabular font-semibold text-content-strong">{formatPercent(project.actualProgress)}</span>
                </p>
                <p>
                  <span className="text-content-muted">Planificado </span>
                  <span className="tabular font-semibold text-content-strong">{formatPercent(project.plannedProgress)}</span>
                </p>
              </div>
              <ProgressBar
                value={project.actualProgress}
                plannedValue={project.plannedProgress}
                tone={isBehind ? "danger" : "success"}
                label={`Avance real de ${project.name}`}
              />
            </div>
          )
        : (
            <p className="rounded-xl bg-canvas px-3 py-2.5 text-sm text-content-muted">{EMPTY_PROJECT_MESSAGE}</p>
          )}

      <dl className="grid grid-cols-2 gap-3 text-sm">
        <div className="flex flex-col gap-0.5">
          <dt className="text-content-muted">Partidas</dt>
          <dd className="tabular font-semibold text-content-strong">{project.workItemCount}</dd>
        </div>
        <div className="flex flex-col gap-0.5">
          <dt className="text-content-muted">Fecha de corte</dt>
          <dd className="font-semibold text-content-strong">
            {project.cutoffDate ? formatLongDate(project.cutoffDate) : "Hoy (sin fecha de corte)"}
          </dd>
        </div>
        {(project.startDate || project.endDate) && (
          <div className="col-span-2 flex items-center gap-1.5 text-content-muted">
            <CalendarDays className="h-4 w-4 shrink-0" aria-hidden />
            <span>
              {project.startDate ? formatLongDate(project.startDate) : "Sin inicio"}
              {" → "}
              {project.endDate ? formatLongDate(project.endDate) : "sin término"}
            </span>
          </div>
        )}
      </dl>

      <div className="mt-auto flex flex-wrap items-center gap-2 border-t border-line/10 pt-4">
        <Button size="sm" onClick={onOpen} aria-label={`Abrir ${project.name}`}>
          Abrir
        </Button>
        {canSeePeople && (
          <Button size="sm" variant="secondary" onClick={onPeople} aria-label={`Personas de ${project.name}`}>
            <Users className="h-4 w-4" aria-hidden />
            Personas
          </Button>
        )}
        {canEdit && (
          <Button size="sm" variant="secondary" disabled={isBusy} onClick={onEdit} aria-label={`Editar ${project.name}`}>
            <Pencil className="h-4 w-4" aria-hidden />
            Editar
          </Button>
        )}
        {canEdit && project.status === "borrador" && (
          <Button size="sm" variant="secondary" disabled={isBusy} onClick={onImport} aria-label={`Cargar documentos de ${project.name}`}>
            <FileUp className="h-4 w-4" aria-hidden />
            Cargar documentos
          </Button>
        )}
        {canChangeStatus && project.status !== "activo" && (
          <Button
            size="sm"
            variant="secondary"
            disabled={isBusy || !isLocated}
            title={isLocated ? undefined : "Ubica la obra con su dirección para activarla"}
            onClick={() => onChangeStatus("activo")}
            aria-label={`Activar ${project.name}`}
          >
            <CheckCircle2 className="h-4 w-4" aria-hidden />
            Activar
          </Button>
        )}
        {canChangeStatus && project.status !== "archivado" && (
          <Button
            size="sm"
            variant="ghost"
            disabled={isBusy}
            onClick={() => onChangeStatus("archivado")}
            aria-label={`Archivar ${project.name}`}
          >
            <Archive className="h-4 w-4" aria-hidden />
            Archivar
          </Button>
        )}
      </div>
    </Card>
  );
}
