import { FolderPlus } from "lucide-react";

import { PROJECT_STATUS_LABELS } from "@/shared/lib/project-selection";
import { Button } from "@/shared/ui";
import { FilterIcon, SortIcon } from "@/shared/ui/icons";
import { OptionPopover, SearchField } from "@/shared/ui/work-item-toolbar";
import type { ProjectStatus } from "@/types";

import { PROJECT_SORT_OPTIONS, type ProjectSort, type ProjectStatusFilter } from "../lib/filter-projects";

const STATUS_ORDER: ProjectStatus[] = ["activo", "borrador", "archivado"];

const STATUS_OPTIONS: ReadonlyArray<{ value: ProjectStatusFilter; label: string }> = [
  { value: "all", label: "Todos los estados" },
  ...STATUS_ORDER.map((status) => ({ value: status, label: PROJECT_STATUS_LABELS[status] })),
];

interface ProjectsToolbarProps {
  query: string;
  status: ProjectStatusFilter;
  sort: ProjectSort;
  canCreateProject: boolean;
  onQueryChange: (query: string) => void;
  onStatusChange: (status: ProjectStatusFilter) => void;
  onSortChange: (sort: ProjectSort) => void;
  onCreateProject: () => void;
}

export function ProjectsToolbar({
  query,
  status,
  sort,
  canCreateProject,
  onQueryChange,
  onStatusChange,
  onSortChange,
  onCreateProject,
}: ProjectsToolbarProps) {
  return (
    <header className="flex items-center gap-2 sm:justify-between">
      <SearchField
        value={query}
        onChange={onQueryChange}
        placeholder="Buscar proyecto…"
        label="Buscar proyecto por nombre o dirección"
      />
      <div className="flex shrink-0 items-center gap-2">
        <OptionPopover
          icon={<FilterIcon className="h-[18px] w-[18px]" />}
          triggerLabel={status === "all" ? "Filtrar" : "Filtrar (filtro activo)"}
          dialogLabel="Filtrar proyectos por estado"
          options={STATUS_OPTIONS}
          selectedValue={status}
          isActive={status !== "all"}
          onChange={onStatusChange}
        />
        <OptionPopover
          icon={<SortIcon className="h-[18px] w-[18px]" />}
          triggerLabel="Ordenar"
          dialogLabel="Ordenar proyectos"
          options={PROJECT_SORT_OPTIONS}
          selectedValue={sort}
          onChange={onSortChange}
        />
        {canCreateProject && (
          <Button
            size="sm"
            aria-label="Nuevo proyecto"
            onClick={onCreateProject}
            className="h-11 w-11 !rounded-full px-0 sm:w-auto sm:!rounded-xl sm:px-4"
          >
            <FolderPlus className="h-5 w-5" aria-hidden />
            <span className="hidden sm:inline">Nuevo proyecto</span>
          </Button>
        )}
      </div>
    </header>
  );
}
