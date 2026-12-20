import { Sparkles } from "lucide-react";

import { cn } from "@/shared/lib/utils";

interface ModelOriginBadgeProps {
  page?: number | null;
  source?: string | null;
  className?: string;
}

/** Marca un dato que leyó el asistente (no una planilla): con su página para revisarlo contra el PDF. */
export function ModelOriginBadge({ page, source, className }: ModelOriginBadgeProps) {
  const label = page ? `Asistente · pág. ${page}` : "Asistente";

  return (
    <span
      title={`Leído por el asistente${source ? `: ${source}` : ""}. Revísalo antes de aplicar.`}
      className={cn(
        "inline-flex shrink-0 items-center gap-1 whitespace-nowrap rounded-full bg-brand-50 px-2 py-0.5 text-xs font-semibold text-brand-800 ring-1 ring-inset ring-brand-600/25",
        className,
      )}
    >
      <Sparkles className="h-3 w-3" aria-hidden />
      {label}
    </span>
  );
}
