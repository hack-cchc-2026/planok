"use client";

import type { ModuleKey, Permissions } from "@/types";

import { PROJECT_MODULES, toggleProjectPermission } from "../lib/project-permissions";

interface ProjectPermissionsMatrixProps {
  enabledModules: ModuleKey[];
  permissions: Permissions;
  /** Los de la organización: ya valen aquí y no se pueden quitar desde el proyecto. */
  inherited?: Permissions;
  onChange: (permissions: Permissions) => void;
}

export function ProjectPermissionsMatrix({ enabledModules, permissions, inherited = {}, onChange }: ProjectPermissionsMatrixProps) {
  const modules = PROJECT_MODULES.filter(({ module }) => enabledModules.includes(module));

  return (
    <fieldset className="flex flex-col gap-2">
      <legend className="sr-only">Permisos en el proyecto</legend>
      {modules.map(({ module, label, actions }) => (
        <div key={module} className="flex flex-wrap items-center gap-x-4 gap-y-1 rounded-xl bg-canvas px-3 py-2">
          <span className="w-40 text-sm font-medium text-content-strong">{label}</span>
          {actions.map(({ action, label: actionLabel }) => {
            const isInherited = (inherited[module] ?? []).includes(action);
            const isChecked = isInherited || (permissions[module] ?? []).includes(action);
            return (
              <label key={action} className="flex items-center gap-1.5 text-sm text-content">
                <input
                  type="checkbox"
                  className="h-4 w-4 accent-brand-600"
                  checked={isChecked}
                  disabled={isInherited}
                  aria-label={`${label}: ${actionLabel}`}
                  onChange={() => onChange(toggleProjectPermission(permissions, module, action))}
                />
                {actionLabel}
                {isInherited && <span className="text-xs text-content-faint">(organización)</span>}
              </label>
            );
          })}
        </div>
      ))}
    </fieldset>
  );
}
