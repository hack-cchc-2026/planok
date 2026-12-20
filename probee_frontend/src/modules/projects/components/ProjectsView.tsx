"use client";

import { FolderPlus } from "lucide-react";
import { useRouter } from "next/navigation";
import { useState } from "react";

import { hasPermission } from "@/shared/lib/permissions";
import { buildProjectChanges, useProjectSelectionContext } from "@/shared/lib/project-selection";
import { useSession } from "@/shared/lib/session";
import { Button, EmptyState, ErrorState, PageHeader, PageSkeleton } from "@/shared/ui";
import { ProjectFormModal } from "@/shared/ui/project";
import type { ProjectCard as ProjectCardData, ProjectStatus } from "@/types";

import { ProjectCard } from "./ProjectCard";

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
    <div className="flex flex-col gap-6 p-4 md:p-8">
      <PageHeader
        title="Proyectos"
        description="Cada proyecto de la organización tiene sus propios planos, partidas, evidencias, panel e informe. Abre uno para trabajar en él."
        action={canCreateProject
          ? (
              <Button onClick={selection.openCreateProject}>
                <FolderPlus className="h-5 w-5" aria-hidden />
                Nuevo proyecto
              </Button>
            )
          : undefined}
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
        : (
            <ul className="grid gap-4 lg:grid-cols-2">
              {projects.map((project) => (
                <li key={project.id}>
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
