import {
  Bot,
  Camera,
  History,
  PlugZap,
  ClipboardCheck,
  FileText,
  FolderKanban,
  LayoutDashboard,
  ListChecks,
  Map,
  Receipt,
} from "lucide-react";
import { hasPermission } from "@/shared/lib/permissions";
import type { ModuleKey, PermissionAction, Permissions } from "@/types";
import type { NavItem } from "./nav-types";

interface NavDefinition extends NavItem {
  module: ModuleKey;
  action: PermissionAction;
}

// El orden define la prioridad del menú y la página de inicio (la primera disponible).
const NAV_DEFINITIONS: NavDefinition[] = [
  { label: "Plano", href: "/plan", icon: Map, isAvailable: true, module: "plan", action: "read" },
  { label: "Proyectos", href: "/projects", icon: FolderKanban, isAvailable: true, module: "plan", action: "read" },
  { label: "Criterios", href: "/criteria", icon: ListChecks, isAvailable: true, module: "plan", action: "read" },
  { label: "Panel", href: "/dashboard", icon: LayoutDashboard, isAvailable: true, module: "dashboard", action: "read" },
  { label: "Auditar", href: "/audit", icon: Camera, isAvailable: true, module: "evidence", action: "write" },
  { label: "Revisión", href: "/review", icon: ClipboardCheck, isAvailable: true, module: "review", action: "read" },
  { label: "Informe", href: "/report", icon: FileText, isAvailable: true, module: "report", action: "read" },
  { label: "Estados de pago", href: "/payments", icon: Receipt, isAvailable: true, module: "budget", action: "read" },
  { label: "Asistente", href: "/assistant", icon: Bot, isAvailable: true, module: "assistant", action: "read" },
  { label: "Agentes MCP", href: "/connections", icon: PlugZap, isAvailable: true, module: "mcp", action: "read" },
];

// Visible para todas las personas: cada una ve al menos su propio registro.
const ACTIVITY_ITEM: NavItem = { label: "Actividad", href: "/activity", icon: History, isAvailable: true };

export function buildNavigationItems(permissions: Permissions | undefined): NavItem[] {
  const items = NAV_DEFINITIONS
    .filter((item) => hasPermission(permissions, item.module, item.action))
    .map(({ label, href, icon, isAvailable }) => ({ label, href, icon, isAvailable }));
  return items.length > 0 ? [...items, ACTIVITY_ITEM] : [];
}

export function resolveHomePath(permissions: Permissions | undefined): string | null {
  return buildNavigationItems(permissions).find((item) => item.isAvailable && item.href !== ACTIVITY_ITEM.href)?.href ?? null;
}
