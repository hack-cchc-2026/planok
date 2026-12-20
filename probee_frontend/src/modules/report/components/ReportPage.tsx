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
        "grid grid-flow-row-dense grid-cols-1 gap-4 md:grid-cols-2 md:gap-6 xl:grid-cols-3 print:flex print:flex-col print:gap-2.5",
        startsOnNewPage && "print:break-before-page",
      )}
    >
      {children}
    </article>
  );
}
