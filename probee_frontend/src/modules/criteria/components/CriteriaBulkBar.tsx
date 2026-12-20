import { Check, X } from "lucide-react";
import { cn } from "@/shared/lib/utils";
import { Button } from "@/shared/ui";

interface CriteriaBulkBarProps {
  count: number;
  isBusy: boolean;
  canAcceptAny: boolean;
  canDiscardAny: boolean;
  onAccept: () => void;
  onDiscard: () => void;
}

export function CriteriaBulkBar({ count, isBusy, canAcceptAny, canDiscardAny, onAccept, onDiscard }: CriteriaBulkBarProps) {
  const hasSelection = count > 0;

  return (
    <div
      className={cn(
        "sticky top-2 z-10 flex flex-wrap items-center gap-3 rounded-2xl border px-4 py-2.5 transition-colors",
        hasSelection
          ? "border-accent/30 bg-accent/10 shadow-sm backdrop-blur"
          : "border-line/10 bg-surface text-content-muted",
      )}
    >
      <span className={cn("text-sm", hasSelection ? "font-semibold text-content-strong" : "font-medium")}>
        {hasSelection ? `${count} seleccionados` : "Selecciona criterios para revisarlos en lote"}
      </span>
      <div className="flex w-full gap-2 sm:ml-auto sm:w-auto">
        <Button size="sm" aria-label="Aceptar seleccionados" className="flex-1 sm:flex-none" disabled={isBusy || !canAcceptAny} onClick={onAccept}>
          <Check className="h-4 w-4" aria-hidden />
          Aceptar
          <span className="hidden sm:inline">seleccionados</span>
        </Button>
        <Button variant="secondary" size="sm" className="flex-1 sm:flex-none" aria-label="Descartar seleccionados" disabled={isBusy || !canDiscardAny} onClick={onDiscard}>
          <X className="h-4 w-4" aria-hidden />
          Descartar
          <span className="hidden sm:inline">seleccionados</span>
        </Button>
      </div>
    </div>
  );
}
