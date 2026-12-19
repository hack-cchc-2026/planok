import { AlertTriangle, Check, CircleDashed, Clock3, Eye, type LucideIcon } from "lucide-react";

import {
  describeWorkItemStatus,
  STATUS_TONE_HEX,
  WORK_ITEM_STATUS_TONES,
} from "@/shared/lib/constants";
import { cn } from "@/shared/lib/utils";
import type { WorkItemStatus, WorkItemStatusNote } from "@/types";

const PIN_ICONS: Record<WorkItemStatus, LucideIcon> = {
  cumplida: Check,
  observada: AlertTriangle,
  en_revision: Eye,
  atrasada: Clock3,
  pendiente: CircleDashed,
};

interface WorkItemPinButtonProps {
  workItemId: string;
  name: string;
  status: WorkItemStatus;
  statusNotes?: readonly WorkItemStatusNote[];
  isSelected: boolean;
  isDimmed: boolean;
  onSelect: (workItemId: string) => void;
}

export function WorkItemPinButton({
  workItemId,
  name,
  status,
  statusNotes,
  isSelected,
  isDimmed,
  onSelect,
}: WorkItemPinButtonProps) {
  const Icon = PIN_ICONS[status];
  const color = STATUS_TONE_HEX[WORK_ITEM_STATUS_TONES[status]];
  const statusLabel = describeWorkItemStatus(status, statusNotes);

  return (
    <button
      type="button"
      onClick={() => onSelect(workItemId)}
      aria-label={`${name}: ${statusLabel}`}
      title={`${name} · ${statusLabel}`}
      disabled={isDimmed}
      className={cn(
        "group flex flex-col items-center gap-0.5 outline-none transition-opacity duration-200",
        isDimmed && "opacity-25",
      )}
    >
      <span
        className={cn(
          "flex h-7 w-7 items-center justify-center rounded-full border-[3px] bg-white shadow-raised transition-transform duration-150 group-hover:scale-110 group-focus-visible:scale-110",
          isSelected && "scale-110 ring-4 ring-white/80",
        )}
        style={{ borderColor: color, color }}
      >
        <Icon className="h-3.5 w-3.5" strokeWidth={2.8} aria-hidden />
      </span>

      <span
        className={cn(
          "rounded bg-white/90 px-1 text-[0.6875rem] font-bold text-slate-900 opacity-0 shadow-sm transition-opacity group-hover:opacity-100 group-focus-visible:opacity-100",
          isSelected && "opacity-100",
        )}
      >
        {workItemId}
      </span>
    </button>
  );
}
