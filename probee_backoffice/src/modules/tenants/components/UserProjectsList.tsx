"use client";

import { countPermissions } from "@/shared/lib/permissions";
import type { ModuleCatalogItem, ModuleKey, Permissions, TenantProject } from "@/types/platform";

interface UserProjectsListProps {
  catalog: ModuleCatalogItem[];
  projects: TenantProject[] | null;
  projectPermissions: Record<string, Permissions>;
}

/** Proyectos donde la persona tiene permisos propios. Se cambian en la web, en Proyectos > Personas. */
export function UserProjectsList({ catalog, projects, projectPermissions }: UserProjectsListProps) {
  const labels = new Map(catalog.map((item) => [item.module, item.label]));
  const names = new Map((projects ?? []).map((project) => [project.id, project.name]));
  const entries = Object.entries(projectPermissions).filter(([, permissions]) => countPermissions(permissions) > 0);

  if (entries.length === 0)
    return <p className="text-sm text-content-muted">No tiene permisos en proyectos específicos.</p>;

  return (
    <ul className="flex flex-col gap-1.5" aria-label="Proyectos con permisos">
      {entries.map(([projectId, permissions]) => (
        <li key={projectId} className="rounded-xl bg-canvas px-3 py-2 text-sm">
          <p className="font-medium text-content-strong">{names.get(projectId) ?? projectId}</p>
          <p className="text-content-muted">
            {Object.entries(permissions)
              .map(([module, actions]) => `${labels.get(module as ModuleKey) ?? module}: ${(actions ?? []).join(", ")}`)
              .join(" · ")}
          </p>
        </li>
      ))}
    </ul>
  );
}
