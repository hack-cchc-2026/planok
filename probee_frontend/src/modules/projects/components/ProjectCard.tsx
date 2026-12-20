import { Archive, CalendarDays, CheckCircle2, FileUp, MapPin } from "lucide-react";

import { formatDecimal, formatLongDate } from "@/shared/lib/format";
import { PROJECT_STATUS_LABELS, PROJECT_STATUS_TONES } from "@/shared/lib/project-selection";
import { cn } from "@/shared/lib/utils";
import { Badge, Button, Card, ProgressBar } from "@/shared/ui";
import type { ProjectCard as ProjectCardData, ProjectStatus } from "@/types";

import { ProjectCardMenu } from "./ProjectCardMenu";

export const EMPTY_PROJECT_MESSAGE
  = "Este proyecto aún no tiene partidas. Cárgalas desde su presupuesto y su Carta Gantt con \"Cargar documentos\".";

interface ProjectCardProps {
  project: ProjectCardData;
  isSelected: boolean;
  isBusy: boolean;
  canEdit: boolean;
  canChangeStatus: boolean;
  onOpen: () => void;
  onEdit: () => void;
  onImport: () => void;
  onChangeStatus: (status: ProjectStatus) => void;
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
  onOpen,
  onEdit,
  onImport,
  onChangeStatus,
}: ProjectCardProps) {
  const hasWorkItems = project.workItemCount > 0;
  const isBehind = project.actualProgress < project.plannedProgress;
  const hasActions = (canEdit && project.status === "borrador")
    || (canChangeStatus && project.status !== "activo")
    || (canChangeStatus && project.status !== "archivado");

  return (
    <Card
      aria-label={project.name}
      role="group"
      className={cn(
        "relative flex h-full flex-col gap-4 p-5 transition-[box-shadow,border-color] duration-150 hover:border-line/20 hover:shadow-raised",
        isSelected && "ring-1 ring-brand-600/30",
      )}
    >
      <div className="flex flex-col-reverse items-start gap-2 sm:flex-row sm:justify-between sm:gap-3">
        <div className="flex w-full min-w-0 flex-col gap-1 sm:w-auto">
          <h2 className="truncate text-lg font-semibold text-content-strong">
            <button
              type="button"
              onClick={onOpen}
              aria-label={`Abrir ${project.name}`}
              className="truncate text-left outline-none after:absolute after:inset-0 after:rounded-2xl after:content-[''] focus-visible:after:outline-2 focus-visible:after:outline-offset-2 focus-visible:after:outline-accent"
            >
              {project.name}
            </button>
          </h2>
          {project.address && (
            <p className="flex items-center gap-1.5 text-sm text-content-muted">
              <MapPin className="h-4 w-4 shrink-0" aria-hidden />
              <span className="truncate">{project.address}</span>
            </p>
          )}
        </div>
        <div className="flex w-full shrink-0 items-center gap-2 sm:w-auto">
          {isSelected && <Badge tone="brand">Abierto</Badge>}
          <Badge tone={PROJECT_STATUS_TONES[project.status]}>{PROJECT_STATUS_LABELS[project.status]}</Badge>
          {canEdit && (
            <div className="ml-auto sm:ml-0">
              <ProjectCardMenu projectName={project.name} isBusy={isBusy} onEdit={onEdit} />
            </div>
          )}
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

      {hasActions && (
        <div className="relative z-10 mt-auto flex flex-wrap items-center gap-2 border-t border-line/10 pt-4">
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
              disabled={isBusy}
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
      )}
    </Card>
  );
}
