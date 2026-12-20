import type { ReactNode } from "react";

import { cn } from "@/shared/lib/utils";
import { Card } from "@/shared/ui";

interface ReportSectionProps {
  className?: string;
  title: string;
  description?: string;
  action?: ReactNode;
  children: ReactNode;
}

export function ReportSection({ className, title, description, action, children }: ReportSectionProps) {
  return (
    <Card className={cn("flex min-w-0 flex-col gap-3 p-4 print:gap-2 print:break-inside-avoid print:rounded-lg print:border-line/20 print:p-3 print:shadow-none md:p-5", className)}>
      <div className="flex items-start justify-between gap-3">
        <div className="flex min-w-0 flex-col gap-0.5">
          <h2 className="text-lg font-semibold text-content-strong print:text-sm md:text-base">{title}</h2>
          {description && (
            <p className="text-base text-content-muted print:text-[11px] md:text-sm">{description}</p>
          )}
        </div>
        {action}
      </div>
      {children}
    </Card>
  );
}
