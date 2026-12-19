import type { WorkItemStatus } from "@/types";

import {
  WORK_ITEM_STATUS_CLASSES,
  WORK_ITEM_STATUS_LABELS,
} from "../lib/constants";

interface StatusChipProps {
  status: WorkItemStatus;
}

export function StatusChip({ status }: StatusChipProps) {
  const classes = `inline-flex items-center rounded-full px-3 py-1 text-sm font-medium ${WORK_ITEM_STATUS_CLASSES[status]}`;

  return <span className={classes}>{WORK_ITEM_STATUS_LABELS[status]}</span>;
}
