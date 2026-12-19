import type { HTMLAttributes } from "react";

import { cn } from "../lib/utils";

export function Card({ className, ...cardProps }: HTMLAttributes<HTMLDivElement>) {
  return (
    <div
      className={cn(
        "rounded-2xl border border-line/[0.08] bg-surface shadow-card",
        className,
      )}
      {...cardProps}
    />
  );
}
