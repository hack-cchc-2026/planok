import {
  Camera,
  ClipboardCheck,
  FileText,
  LayoutDashboard,
  Map,
  type LucideIcon,
} from "lucide-react";

import type { Role } from "@/types";

export interface NavigationItem {
  href: string;
  label: string;
  icon: LucideIcon;
  isAvailable: boolean;
}

const PLAN_ITEM: NavigationItem = { href: "/plan", label: "Plano", icon: Map, isAvailable: true };
const DASHBOARD_ITEM: NavigationItem = {
  href: "/dashboard",
  label: "Panel",
  icon: LayoutDashboard,
  isAvailable: true,
};

export const NAVIGATION_ITEMS: Record<Role, NavigationItem[]> = {
  auditor: [
    PLAN_ITEM,
    { href: "/audit", label: "Auditar", icon: Camera, isAvailable: false },
    DASHBOARD_ITEM,
  ],
  revisor: [
    DASHBOARD_ITEM,
    { href: "/review", label: "Revisión", icon: ClipboardCheck, isAvailable: false },
    PLAN_ITEM,
  ],
  mandante: [
    DASHBOARD_ITEM,
    PLAN_ITEM,
    { href: "/report", label: "Informe", icon: FileText, isAvailable: false },
  ],
};
