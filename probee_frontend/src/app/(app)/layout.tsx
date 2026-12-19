import type { ReactNode } from "react";

import { AuthenticatedShell } from "@/core/layout";

interface AppLayoutProps {
  children: ReactNode;
}

export default function AppLayout({ children }: AppLayoutProps) {
  return <AuthenticatedShell>{children}</AuthenticatedShell>;
}
