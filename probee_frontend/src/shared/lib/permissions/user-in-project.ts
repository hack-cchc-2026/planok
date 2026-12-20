import type { PermissionAction, Permissions, SessionUser } from "@/types";

const ACTION_ORDER: PermissionAction[] = ["read", "write", "approve"];

export function mergePermissions(...maps: (Permissions | undefined)[]): Permissions {
  const merged: Permissions = {};
  for (const permissions of maps) {
    for (const [module, actions] of Object.entries(permissions ?? {}) as [keyof Permissions, PermissionAction[]][]) {
      const current = new Set([...(merged[module] ?? []), ...actions]);
      merged[module] = ACTION_ORDER.filter((action) => current.has(action));
    }
  }
  return merged;
}

/** La persona con los permisos que tiene en el proyecto: los de la organización más los de ese proyecto. */
export function userInProject(user: SessionUser, projectId: string | null | undefined): SessionUser {
  const extra = projectId ? user.projectPermissions?.[projectId] : undefined;
  if (!extra)
    return user;
  return { ...user, permissions: mergePermissions(user.permissions, extra) };
}

/** Todo lo que la persona puede hacer en algún proyecto: sirve para saber si tiene acceso antes de elegir uno. */
export function permissionsInAnyProject(user: SessionUser): Permissions {
  return mergePermissions(user.permissions, ...Object.values(user.projectPermissions ?? {}));
}
