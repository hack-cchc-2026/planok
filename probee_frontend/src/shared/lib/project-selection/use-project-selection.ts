"use client";

import { useCallback, useEffect, useMemo, useState } from "react";

import type { ProjectCard, ProjectChanges, ProjectDraft, ProjectSummary } from "@/types";

import { useDataSource } from "../data-source";
import { useAsyncData } from "../hooks";
import { useSession } from "../session";
import { resolveSelectedProjectId } from "./resolve-selected-project-id";

export interface ProjectSelection {
  projects: ProjectCard[];
  selectedProject: ProjectCard | null;
  hasLoaded: boolean;
  isLoading: boolean;
  error: string | null;
  reload: () => void;
  selectProject: (projectId: string) => void;
  createProject: (draft: ProjectDraft) => Promise<ProjectSummary>;
  updateProject: (projectId: string, changes: ProjectChanges) => Promise<ProjectSummary>;
}

export function useProjectSelection(isEnabled: boolean): ProjectSelection {
  const dataSource = useDataSource();
  const { session, selectProject } = useSession();
  const storedProjectId = session?.projectId ?? null;
  // Proyecto recién creado: se elige cuando aparece en la lista recargada.
  const [pendingProjectId, setPendingProjectId] = useState<string | null>(null);

  const loadProjects = useCallback(() => dataSource.listProjects(), [dataSource]);
  const { data: projects, error, isLoading, reload } = useAsyncData(loadProjects, isEnabled);

  const resolvedProjectId = useMemo(
    () => (projects ? resolveSelectedProjectId(projects, storedProjectId) : storedProjectId),
    [projects, storedProjectId],
  );

  // La sesión guarda el proyecto elegido; si el guardado ya no existe, se reemplaza por el resuelto.
  useEffect(() => {
    if (!projects)
      return;

    if (pendingProjectId) {
      if (projects.some((project) => project.id === pendingProjectId)) {
        selectProject(pendingProjectId);
        setPendingProjectId(null);
      }

      return;
    }

    if (resolvedProjectId !== storedProjectId)
      selectProject(resolvedProjectId);
  }, [projects, pendingProjectId, resolvedProjectId, storedProjectId, selectProject]);

  const createProject = useCallback(async (draft: ProjectDraft) => {
    const project = await dataSource.createProject(draft);

    setPendingProjectId(project.id);
    reload();

    return project;
  }, [dataSource, reload]);

  const updateProject = useCallback(
    (projectId: string, changes: ProjectChanges) => dataSource.updateProject(projectId, changes),
    [dataSource],
  );

  const selectedProject = projects?.find((project) => project.id === storedProjectId) ?? null;

  return {
    projects: projects ?? [],
    selectedProject,
    hasLoaded: projects !== null,
    isLoading,
    error,
    reload,
    selectProject,
    createProject,
    updateProject,
  };
}
