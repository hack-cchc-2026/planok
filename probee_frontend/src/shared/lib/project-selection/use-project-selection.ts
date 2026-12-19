"use client";

import { useCallback, useEffect, useMemo } from "react";

import { useDataSource } from "../data-source";
import { useAsyncData } from "../hooks";
import { useSession } from "../session";
import { resolveSelectedProjectId } from "./resolve-selected-project-id";

export function useProjectSelection(isEnabled: boolean) {
  const dataSource = useDataSource();
  const { session, selectProject } = useSession();
  const storedProjectId = session?.projectId ?? null;

  const loadProjects = useCallback(() => dataSource.listProjects(), [dataSource]);
  const { data: projects, error, isLoading, reload } = useAsyncData(loadProjects, isEnabled);

  const resolvedProjectId = useMemo(
    () => (projects ? resolveSelectedProjectId(projects, storedProjectId) : storedProjectId),
    [projects, storedProjectId],
  );

  // La sesión guarda el proyecto elegido; si el guardado ya no existe, se reemplaza por el resuelto.
  useEffect(() => {
    if (projects && resolvedProjectId !== storedProjectId)
      selectProject(resolvedProjectId);
  }, [projects, resolvedProjectId, storedProjectId, selectProject]);

  const selectedProject = projects?.find((project) => project.id === storedProjectId) ?? null;

  return {
    projects: projects ?? [],
    selectedProject,
    hasLoaded: projects !== null,
    isLoading,
    error,
    reload,
    selectProject,
  };
}
