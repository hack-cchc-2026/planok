import {
  Camera,
  ClipboardCheck,
  FileText,
  LayoutDashboard,
  Map,
} from "lucide-react";

import type { Role } from "@/types";

import type { NavItem } from "./nav-types";

const PLAN_ITEM: NavItem = { label: "Plano", href: "/plan", icon: Map, isAvailable: true };
const DASHBOARD_ITEM: NavItem = {
  label: "Panel",
  href: "/dashboard",
  icon: LayoutDashboard,
  isAvailable: true,
};
const AUDIT_ITEM: NavItem = { label: "Auditar", href: "/audit", icon: Camera, isAvailable: true };
const REVIEW_ITEM: NavItem = {
  label: "Revisión",
  href: "/review",
  icon: ClipboardCheck,
  isAvailable: true,
};
const REPORT_ITEM: NavItem = { label: "Informe", href: "/report", icon: FileText, isAvailable: true };

export const NAVIGATION_ITEMS: Record<Role, NavItem[]> = {
  auditor: [PLAN_ITEM, AUDIT_ITEM, DASHBOARD_ITEM],
  revisor: [DASHBOARD_ITEM, REVIEW_ITEM, PLAN_ITEM, REPORT_ITEM],
  mandante: [DASHBOARD_ITEM, PLAN_ITEM, REPORT_ITEM],
};
