import type { ReactNode } from "react";

import { cn } from "@/shared/lib/utils";

interface ReportPageProps {
  label: string;
  startsOnNewPage?: boolean;
  children: ReactNode;
}

export function ReportPage({ label, startsOnNewPage = false, children }: ReportPageProps) {
  return (
    <article
      aria-label={label}
      className={cn(
        "flex flex-col gap-4 print:gap-2.5",
        startsOnNewPage && "print:break-before-page",
      )}
    >
      {children}
    </article>
  );
}
