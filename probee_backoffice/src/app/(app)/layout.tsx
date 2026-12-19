import type { ReactNode } from "react";
import { AdminShell } from "@/core/layout/AdminShell";

export default function AppLayout({ children }: { children: ReactNode }) {
  return <AdminShell>{children}</AdminShell>;
}
