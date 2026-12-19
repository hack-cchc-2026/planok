"use client";

import { togglePermission } from "@/shared/lib/permissions";
import type { ModuleCatalogItem, ModuleKey, PermissionAction, Permissions } from "@/types/platform";

const ACTION_COLUMNS: { action: PermissionAction; label: string }[] = [
  { action: "read", label: "Ver" },
  { action: "write", label: "Registrar o cambiar" },
  { action: "approve", label: "Aprobar" },
];

interface PermissionMatrixProps {
  catalog: ModuleCatalogItem[];
  enabledModules: ModuleKey[];
  permissions: Permissions;
  onChange: (permissions: Permissions) => void;
  disabled?: boolean;
}

export function PermissionMatrix({ catalog, enabledModules, permissions, onChange, disabled }: PermissionMatrixProps) {
  const modules = catalog.filter((item) => enabledModules.includes(item.module));

  if (modules.length === 0)
    return <p className="text-sm text-content-muted">La organización no tiene módulos habilitados.</p>;

  return (
    <div className="overflow-x-auto rounded-xl border border-line/10">
      <table className="w-full min-w-[520px] text-left text-sm">
        <caption className="sr-only">Permisos por módulo</caption>
        <thead className="bg-canvas text-xs uppercase tracking-wide text-content-muted">
          <tr>
            <th scope="col" className="px-3 py-2.5 font-semibold">Módulo</th>
            {ACTION_COLUMNS.map((column) => (
              <th key={column.action} scope="col" className="px-3 py-2.5 text-center font-semibold">{column.label}</th>
            ))}
          </tr>
        </thead>
        <tbody className="divide-y divide-line/[0.06]">
          {modules.map((item) => (
            <tr key={item.module}>
              <th scope="row" className="px-3 py-2.5 align-top font-normal">
                <span className="block font-medium text-content-strong">{item.label}</span>
                <span className="block text-xs text-content-muted">{item.description}</span>
              </th>
              {ACTION_COLUMNS.map((column) => {
                const actionInfo = item.actions.find((action) => action.action === column.action);
                if (!actionInfo)
                  return <td key={column.action} className="px-3 py-2.5 text-center text-content-faint" aria-label="No aplica">—</td>;

                const isChecked = permissions[item.module]?.includes(column.action) ?? false;
                return (
                  <td key={column.action} className="px-3 py-2.5 text-center">
                    <input
                      type="checkbox"
                      checked={isChecked}
                      disabled={disabled}
                      title={actionInfo.label}
                      aria-label={`${item.label}: ${actionInfo.label}`}
                      onChange={() => onChange(togglePermission(permissions, item.module, column.action))}
                      className="h-5 w-5 cursor-pointer accent-brand-600 disabled:cursor-not-allowed"
                    />
                  </td>
                );
              })}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
