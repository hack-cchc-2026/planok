import {
  AlertTriangle,
  CheckCircle2,
  CircleDashed,
  Clock3,
  Eye,
  type LucideIcon,
} from "lucide-react";

import {
  describeWorkItemStatus,
  NO_STATUS_NOTES,
  WORK_ITEM_STATUS_TONES,
  type StatusTone,
} from "../lib/constants";
import { cn } from "../lib/utils";
import type { WorkItemStatus, WorkItemStatusNote } from "@/types";

const STATUS_ICONS: Record<WorkItemStatus, LucideIcon> = {
  cumplida: CheckCircle2,
  observada: AlertTriangle,
  en_revision: Eye,
  atrasada: Clock3,
  pendiente: CircleDashed,
};

const TONE_CLASSES: Record<StatusTone, string> = {
  success: "bg-emerald-50 text-emerald-800 ring-emerald-600/25",
  warning: "bg-amber-50 text-amber-900 ring-amber-600/30",
  danger: "bg-red-50 text-red-800 ring-red-600/25",
  neutral: "bg-slate-100 text-slate-700 ring-slate-500/20",
};

interface StatusChipProps {
  status: WorkItemStatus;
  notes?: readonly WorkItemStatusNote[];
  className?: string;
}

export function StatusChip({ status, notes = NO_STATUS_NOTES, className }: StatusChipProps) {
  const Icon = STATUS_ICONS[status];
  const tone = WORK_ITEM_STATUS_TONES[status];

  return (
    <span
      className={cn(
        "inline-flex items-center gap-1.5 whitespace-nowrap rounded-full px-2.5 py-1 text-sm font-medium ring-1 ring-inset md:text-xs",
        TONE_CLASSES[tone],
        className,
      )}
    >
      <Icon className="h-3.5 w-3.5 shrink-0" aria-hidden />
      {describeWorkItemStatus(status, notes)}
    </span>
  );
}
