"use client";

import { useRouter } from "next/navigation";
import { useEffect, type ReactNode } from "react";
import { useSession } from "@/shared/lib/session";
import { PageSkeleton } from "@/shared/ui";
import { AppShell } from "./AppShell";

interface AuthenticatedShellProps {
  children: ReactNode;
}

export function AuthenticatedShell({ children }: AuthenticatedShellProps) {
  const router = useRouter();
  const { user, isReady } = useSession();

  useEffect(() => {
    if (isReady && !user)
      router.replace("/");
  }, [isReady, user, router]);

  if (!isReady || !user)
    return <PageSkeleton />;

  return <AppShell>{children}</AppShell>;
}
