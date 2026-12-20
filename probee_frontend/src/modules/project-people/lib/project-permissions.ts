import type { ModuleKey, PermissionAction, Permissions } from "@/types";

interface ProjectModule {
  module: ModuleKey;
  label: string;
  actions: { action: PermissionAction; label: string }[];
}

/** Módulos que se dan por proyecto. Usuarios, asistente y MCP son de la organización. */
export const PROJECT_MODULES: ProjectModule[] = [
  { module: "plan", label: "Plano", actions: [{ action: "read", label: "Ver" }, { action: "write", label: "Subir planos" }, { action: "approve", label: "Aprobar" }] },
  { module: "evidence", label: "Auditar", actions: [{ action: "read", label: "Ver" }, { action: "write", label: "Registrar" }] },
  { module: "review", label: "Revisión", actions: [{ action: "read", label: "Ver" }, { action: "approve", label: "Confirmar o rechazar" }] },
  { module: "dashboard", label: "Panel", actions: [{ action: "read", label: "Ver" }] },
  { module: "report", label: "Informe", actions: [{ action: "read", label: "Ver" }] },
  { module: "budget", label: "Presupuesto y pagos", actions: [{ action: "read", label: "Ver montos" }, { action: "write", label: "Preparar" }, { action: "approve", label: "Aprobar" }] },
];

const ACTION_ORDER: PermissionAction[] = ["read", "write", "approve"];

/** Marca o desmarca una acción. Registrar o aprobar incluyen ver; quitar «Ver» quita el módulo. */
export function toggleProjectPermission(permissions: Permissions, module: ModuleKey, action: PermissionAction): Permissions {
  const current = new Set(permissions[module] ?? []);
  if (current.has(action)) {
    if (action === "read")
      current.clear();
    else
      current.delete(action);
  }
  else {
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

/** Texto corto de los permisos: «Auditar: ver, registrar · Panel: ver». */
export function describePermissions(permissions: Permissions): string {
  const labels: Record<PermissionAction, string> = { read: "ver", write: "registrar", approve: "aprobar" };
  return PROJECT_MODULES
    .filter(({ module }) => (permissions[module] ?? []).length > 0)
    .map(({ module, label }) => `${label}: ${(permissions[module] ?? []).map((action) => labels[action]).join(", ")}`)
    .join(" · ");
}

export function hasAnyPermission(permissions: Permissions): boolean {
  return Object.values(permissions).some((actions) => (actions ?? []).length > 0);
}
