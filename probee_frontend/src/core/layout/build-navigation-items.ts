import {
  Camera,
  ClipboardCheck,
  FileText,
  LayoutDashboard,
  Map,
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
  { label: "Panel", href: "/dashboard", icon: LayoutDashboard, isAvailable: true, module: "dashboard", action: "read" },
  { label: "Auditar", href: "/audit", icon: Camera, isAvailable: false, module: "evidence", action: "write" },
  { label: "Revisión", href: "/review", icon: ClipboardCheck, isAvailable: false, module: "review", action: "read" },
  { label: "Informe", href: "/report", icon: FileText, isAvailable: false, module: "report", action: "read" },
];

export function buildNavigationItems(permissions: Permissions | undefined): NavItem[] {
  return NAV_DEFINITIONS
    .filter((item) => hasPermission(permissions, item.module, item.action))
    .map(({ label, href, icon, isAvailable }) => ({ label, href, icon, isAvailable }));
}

export function resolveHomePath(permissions: Permissions | undefined): string | null {
  return buildNavigationItems(permissions).find((item) => item.isAvailable)?.href ?? null;
}
