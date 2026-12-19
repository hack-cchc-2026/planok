"use client";

import { createContext, useContext, type ReactNode } from "react";

import type { ProjectSelection } from "./use-project-selection";

export interface ProjectSelectionContextValue extends ProjectSelection {
  /** Quien tiene plan:write puede crear proyectos y editar sus datos. */
  canCreateProject: boolean;
  /** Quien tiene plan:approve puede activar y archivar proyectos. */
  canChangeProjectStatus: boolean;
  /** Quien tiene budget:write elige el modo de pago del proyecto (hasta el primer estado de pago). */
  canChoosePaymentMode?: boolean;
  /** Quien tiene budget:read ve precios y montos; sin él solo porcentajes. */
  canSeeAmounts?: boolean;
  openCreateProject: () => void;
}

const ProjectSelectionContext = createContext<ProjectSelectionContextValue | null>(null);

interface ProjectSelectionProviderProps {
  value: ProjectSelectionContextValue;
  children: ReactNode;
}

/** Comparte con las pantallas los proyectos de la organización y el elegido en la barra superior. */
export function ProjectSelectionProvider({ value, children }: ProjectSelectionProviderProps) {
  return <ProjectSelectionContext.Provider value={value}>{children}</ProjectSelectionContext.Provider>;
}

export function useProjectSelectionContext(): ProjectSelectionContextValue | null {
  return useContext(ProjectSelectionContext);
}
