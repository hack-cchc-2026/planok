import type { Role } from "@/types";

export interface NavigationItem {
  href: string;
  label: string;
}

export const NAVIGATION_ITEMS: Record<Role, NavigationItem[]> = {
  auditor: [{ href: "/plan", label: "Plano" }],
  revisor: [{ href: "/dashboard", label: "Panel" }],
  mandante: [{ href: "/dashboard", label: "Panel" }],
};
