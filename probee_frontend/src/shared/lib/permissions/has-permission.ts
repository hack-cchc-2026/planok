import type { ModuleKey, PermissionAction, Permissions } from "@/types";

export function hasPermission(
  permissions: Permissions | undefined,
  module: ModuleKey,
  action: PermissionAction = "read",
): boolean {
  return permissions?.[module]?.includes(action) ?? false;
}
