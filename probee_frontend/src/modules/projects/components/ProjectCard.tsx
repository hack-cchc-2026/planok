import { CalendarDays, MapPin, MapPinOff } from "lucide-react";

import { formatDecimal, formatLongDate } from "@/shared/lib/format";
import { PROJECT_STATUS_LABELS, PROJECT_STATUS_TONES } from "@/shared/lib/project-selection";
import { cn } from "@/shared/lib/utils";
import { Badge, Card, ProgressBar } from "@/shared/ui";
import type { ProjectCard as ProjectCardData, ProjectStatus } from "@/types";

import { PROJECT_ACTION_ICONS, ProjectCardMenu, type ProjectMenuAction } from "./ProjectCardMenu";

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
  const menuActions: ProjectMenuAction[] = [
    ...(canSeePeople && onPeople
      ? [{ key: "people", label: "Personas", accessibleLabel: `Personas de ${project.name}`, icon: PROJECT_ACTION_ICONS.people, onSelect: onPeople }]
      : []),
    ...(canEdit
      ? [{ key: "edit", label: "Editar proyecto", accessibleLabel: `Editar ${project.name}`, icon: PROJECT_ACTION_ICONS.edit, onSelect: onEdit }]
      : []),
    ...(canEdit && project.status === "borrador"
      ? [{ key: "import", label: "Cargar documentos", accessibleLabel: `Cargar documentos de ${project.name}`, icon: PROJECT_ACTION_ICONS.import, onSelect: onImport }]
      : []),
    ...(canChangeStatus && project.status !== "activo"
      ? [{
          key: "activate",
          label: "Activar",
          accessibleLabel: `Activar ${project.name}`,
          icon: PROJECT_ACTION_ICONS.activate,
          disabled: !isLocated,
          title: isLocated ? undefined : "Ubica la obra con su dirección para activarla",
          onSelect: () => onChangeStatus("activo"),
        }]
      : []),
    ...(canChangeStatus && project.status !== "archivado"
      ? [{
          key: "archive",
          label: "Archivar",
          accessibleLabel: `Archivar ${project.name}`,
          icon: PROJECT_ACTION_ICONS.archive,
          tone: "danger" as const,
          onSelect: () => onChangeStatus("archivado"),
        }]
      : []),
  ];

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
          {isLocated
            ? project.geofenceLabel && (
              <p className="text-sm text-content-muted" title={project.geofenceLabel}>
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
        <div className="flex w-full shrink-0 items-center gap-2 sm:w-auto">
          {isSelected && <Badge tone="brand">Abierto</Badge>}
          <Badge tone={PROJECT_STATUS_TONES[project.status]}>{PROJECT_STATUS_LABELS[project.status]}</Badge>
          {menuActions.length > 0 && (
            <div className="ml-auto sm:ml-0">
              <ProjectCardMenu projectName={project.name} isBusy={isBusy} actions={menuActions} />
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

    </Card>
  );
}
