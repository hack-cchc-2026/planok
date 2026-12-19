import type { ModuleKey, PermissionAction, Permissions } from "@/types/platform";

const ACTION_ORDER: PermissionAction[] = ["read", "write", "approve"];

/** Activa o desactiva una acción. Escribir o aprobar implica leer; quitar lectura quita todo el módulo. */
export function togglePermission(
  permissions: Permissions,
  module: ModuleKey,
  action: PermissionAction,
): Permissions {
  const current = new Set(permissions[module] ?? []);

  if (current.has(action)) {
    if (action === "read")
      current.clear();
    else
      current.delete(action);
  } else {
    current.add(action);
    current.add("read");
  }

  const next: Permissions = { ...permissions };
  if (current.size === 0)
    delete next[module];
  else
    next[module] = ACTION_ORDER.filter((item) => current.has(item));

  return next;
}

/** Quita los permisos de módulos que la organización no tiene habilitados. */
export function limitToEnabledModules(permissions: Permissions, enabledModules: ModuleKey[]): Permissions {
  const enabled = new Set(enabledModules);
  return Object.fromEntries(
    Object.entries(permissions).filter(([module]) => enabled.has(module as ModuleKey)),
  ) as Permissions;
}

export function countPermissions(permissions: Permissions): number {
  return Object.values(permissions).reduce((total, actions) => total + (actions?.length ?? 0), 0);
}
