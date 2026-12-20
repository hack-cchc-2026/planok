import { Check } from "lucide-react";

import { cn } from "@/shared/lib/utils";

interface ImportStepperProps {
  steps: readonly string[];
  current: number;
}

export function ImportStepper({ steps, current }: ImportStepperProps) {
  const visibleCurrent = Math.min(current, steps.length - 1);
  const progress = Math.min(current, steps.length) / steps.length;

  return (
    <nav aria-label="Pasos de la carga" className="flex flex-col gap-3">
      <div className="flex items-baseline justify-between gap-3 md:hidden">
        <p className="text-base font-semibold text-content-strong">{steps[visibleCurrent]}</p>
        <p className="tabular text-sm text-content-muted">
          {current >= steps.length ? "Listo" : `Paso ${current + 1} de ${steps.length}`}
        </p>
      </div>
      <div aria-hidden className="h-1.5 w-full overflow-hidden rounded-full bg-line/[0.08] md:hidden">
        <div className="h-full rounded-full bg-brand-500 transition-[width] duration-300" style={{ width: `${Math.max(progress, 0.08) * 100}%` }} />
      </div>
      <ol aria-label="Pasos" className="hidden items-center gap-3 md:flex">
        {steps.map((label, index) => {
          const isDone = index < current;
          const isCurrent = index === current;

          return (
            <li key={label} aria-current={isCurrent ? "step" : undefined} className="flex min-w-0 flex-1 items-center gap-3 last:flex-none">
              <span className="flex min-w-0 items-center gap-2.5">
                <span
                  className={cn(
                    "tabular flex h-8 w-8 shrink-0 items-center justify-center rounded-full text-sm font-semibold ring-1 ring-inset transition-colors",
                    isDone && "bg-brand-500 text-white ring-brand-500",
                    isCurrent && "bg-brand-50 text-brand-700 ring-brand-500",
                    !isDone && !isCurrent && "bg-surface text-content-muted ring-line/20",
                  )}
                >
                  {isDone ? <Check className="h-4 w-4" aria-hidden /> : index + 1}
                </span>
                <span
                  className={cn(
                    "truncate text-sm",
                    isCurrent ? "font-semibold text-content-strong" : isDone ? "font-medium text-content" : "text-content-muted",
                  )}
                >
                  {`${index + 1}. ${label}`}
                </span>
              </span>
              {index < steps.length - 1 && (
                <span aria-hidden className={cn("h-px min-w-6 flex-1 rounded-full", isDone ? "bg-brand-500/60" : "bg-line/15")} />
              )}
            </li>
          );
        })}
      </ol>
    </nav>
  );
}
