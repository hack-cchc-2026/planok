import type { ReactNode } from "react";

import { cn } from "@/shared/lib/utils";
import { Card } from "@/shared/ui";

interface StepCardProps {
  title: string;
  description?: ReactNode;
  aside?: ReactNode;
  className?: string;
  children: ReactNode;
}

export function StepCard({ title, description, aside, className, children }: StepCardProps) {
  return (
    <Card className={cn("flex min-w-0 flex-col", className)}>
      <div className="flex flex-col gap-3 border-b border-line/[0.07] px-4 py-4 sm:flex-row sm:items-start sm:justify-between md:px-6 md:py-5">
        <div className="flex min-w-0 flex-col gap-1">
          <h2 className="text-lg font-semibold tracking-tight text-content-strong">{title}</h2>
          {description && <p className="max-w-3xl text-base text-content-muted md:text-sm">{description}</p>}
        </div>
        {aside}
      </div>
      <div className="flex min-w-0 flex-col gap-5 px-4 py-4 md:px-6 md:py-5">{children}</div>
    </Card>
  );
}
