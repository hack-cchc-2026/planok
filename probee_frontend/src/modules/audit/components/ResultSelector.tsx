import { AlertTriangle, CheckCircle2, MinusCircle, type LucideIcon } from "lucide-react";

import { RESULT_LABELS } from "@/shared/lib/constants";
import { cn } from "@/shared/lib/utils";
import type { Result } from "@/types";

interface ResultSelectorProps {
  value: Result | null;
  onChange: (result: Result) => void;
}

interface ResultOption {
  result: Result;
  icon: LucideIcon;
  activeClass: string;
}

const RESULT_OPTIONS: ResultOption[] = [
  { result: "cumple", icon: CheckCircle2, activeClass: "border-emerald-600 bg-emerald-50 text-emerald-900" },
  { result: "observado", icon: AlertTriangle, activeClass: "border-amber-600 bg-amber-50 text-amber-900" },
  { result: "no_ejecutado", icon: MinusCircle, activeClass: "border-slate-500 bg-slate-100 text-slate-800" },
];

export function ResultSelector({ value, onChange }: ResultSelectorProps) {
  return (
    <section aria-labelledby="result-title" className="flex flex-col gap-3">
      <h2 id="result-title" className="text-base font-semibold text-content-strong">
        Resultado
      </h2>
      <div role="group" aria-labelledby="result-title" className="grid grid-cols-3 gap-2">
        {RESULT_OPTIONS.map(({ result, icon: Icon, activeClass }) => (
          <button
            key={result}
            type="button"
            aria-pressed={value === result}
            onClick={() => onChange(result)}
            className={cn(
              "flex min-h-[4.5rem] flex-col items-center justify-center gap-1 rounded-xl border-2 px-1 text-base font-semibold transition-colors focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent md:text-sm",
              value === result
                ? activeClass
                : "border-line/15 bg-surface text-content hover:bg-hover/[0.04]",
            )}
          >
            <Icon className="h-6 w-6" aria-hidden />
            {RESULT_LABELS[result]}
          </button>
        ))}
      </div>
    </section>
  );
}
