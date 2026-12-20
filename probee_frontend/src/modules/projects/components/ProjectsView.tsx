"use client";

import { FolderPlus, SearchX } from "lucide-react";
import { useRouter } from "next/navigation";
import { useMemo, useState } from "react";

import { hasPermission } from "@/shared/lib/permissions";
import { buildProjectChanges, useProjectSelectionContext } from "@/shared/lib/project-selection";
import { useSession } from "@/shared/lib/session";
import { EmptyState, ErrorState, PageSkeleton } from "@/shared/ui";
import { ProjectFormModal } from "@/shared/ui/project";
import type { ProjectCard as ProjectCardData, ProjectStatus } from "@/types";

import {
  DEFAULT_PROJECT_SORT,
  filterProjects,
  type ProjectSort,
  type ProjectStatusFilter,
} from "../lib/filter-projects";
import { ProjectCard } from "./ProjectCard";
import { ProjectsToolbar } from "./ProjectsToolbar";

const CONFIRM_MESSAGES: Partial<Record<ProjectStatus, (name: string) => string>> = {
  archivado: (name) => `"${name}" quedará archivado: se podrá consultar, pero no recibirá evidencias nuevas. ¿Continuar?`,
};

export function ProjectsView() {
  const router = useRouter();
  const selection = useProjectSelectionContext();
  const { user } = useSession();
  const canSeePeople = hasPermission(user?.permissions, "users", "read");
  const [editingProject, setEditingProject] = useState<ProjectCardData | null>(null);
  const [busyProjectId, setBusyProjectId] = useState<string | null>(null);
  const [actionError, setActionError] = useState<string | null>(null);
  const [query, setQuery] = useState("");
  const [status, setStatus] = useState<ProjectStatusFilter>("all");
  const [sort, setSort] = useState<ProjectSort>(DEFAULT_PROJECT_SORT);
  const allProjects = selection?.projects;
  const visibleProjects = useMemo(
    () => filterProjects(allProjects ?? [], query, status, sort),
    [allProjects, query, status, sort],
  );

  if (!selection)
    return null;

  if (!selection.hasLoaded && selection.error)
    return <ErrorState message={selection.error} onRetry={selection.reload} />;

  if (!selection.hasLoaded)
    return <PageSkeleton />;

  const { projects, selectedProject, canCreateProject, canChangeProjectStatus } = selection;

  function open(projectId: string) {
    selection?.selectProject(projectId);
    router.push("/plan");
  }

  async function changeStatus(project: ProjectCardData, status: ProjectStatus) {
    const confirmMessage = CONFIRM_MESSAGES[status];

    if (confirmMessage && !window.confirm(confirmMessage(project.name)))
      return;

    setActionError(null);
    setBusyProjectId(project.id);

    try {
      await selection?.updateProject(project.id, { status });
    }
    catch (caughtError) {
      setActionError(caughtError instanceof Error ? caughtError.message : "No se pudo cambiar el estado del proyecto.");
    }
    finally {
      setBusyProjectId(null);
    }
  }

  return (
    <div className="flex w-full flex-col gap-6 px-4 py-4 md:px-6 md:py-6">
      <ProjectsToolbar
        query={query}
        status={status}
        sort={sort}
        canCreateProject={canCreateProject}
        onQueryChange={setQuery}
        onStatusChange={setStatus}
        onSortChange={setSort}
        onCreateProject={selection.openCreateProject}
      />
      {actionError && (
        <p role="alert" className="rounded-xl bg-red-50 px-3 py-2 text-sm text-red-700">
          {actionError}
        </p>
      )}

      {projects.length === 0
        ? (
            <EmptyState
              icon={FolderPlus}
              title="Aún no hay proyectos"
              message={canCreateProject
                ? "Crea el primero con \"Nuevo proyecto\"."
                : "Quien administra el plan de tu organización puede crear el primero."}
            />
          )
        : visibleProjects.length === 0
          ? (
              <EmptyState
                icon={SearchX}
                title="Sin resultados"
                message="Ningún proyecto coincide con la búsqueda o el filtro."
              />
            )
          : (
            <ul className="grid gap-4 lg:grid-cols-2 2xl:grid-cols-3">
              {visibleProjects.map((project) => (
                <li key={project.id} className="min-w-0">
                  <ProjectCard
                    project={project}
                    isSelected={project.id === selectedProject?.id}
                    isBusy={busyProjectId === project.id}
                    canEdit={canCreateProject}
                    canChangeStatus={canChangeProjectStatus}
                    canSeePeople={canSeePeople}
                    onPeople={() => router.push(`/projects/people?project=${encodeURIComponent(project.id)}`)}
                    onOpen={() => open(project.id)}
                    onEdit={() => setEditingProject(project)}
                    onImport={() => router.push(`/projects/import?project=${encodeURIComponent(project.id)}`)}
                    onChangeStatus={(status) => changeStatus(project, status)}
                  />
                </li>
              ))}
            </ul>
          )}

      <ProjectFormModal
        isOpen={editingProject !== null}
        project={editingProject}
        canChoosePaymentMode={selection.canChoosePaymentMode ?? false}
        onClose={() => setEditingProject(null)}
        onSubmit={async (values) => {
          if (!editingProject)
            return;

          const changes = buildProjectChanges(editingProject, values);

          if (Object.keys(changes).length > 0)
            await selection.updateProject(editingProject.id, changes);
        }}
      />
    </div>
  );
}
