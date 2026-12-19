import {
  STATUS_TONE_HEX,
  WORK_ITEM_STATUS_LABELS,
  WORK_ITEM_STATUS_TONES,
} from "@/shared/lib/constants";
import type { WorkItemStatus } from "@/types";

const STATUS_ORDER: WorkItemStatus[] = [
  "cumplida",
  "en_revision",
  "observada",
  "atrasada",
  "pendiente",
];

interface StatusBreakdownProps {
  statuses: Record<string, WorkItemStatus>;
}

export function StatusBreakdown({ statuses }: StatusBreakdownProps) {
  const statusValues = Object.values(statuses);
  const total = statusValues.length;

  const counts = STATUS_ORDER.map((status) => ({
    status,
    count: statusValues.filter((value) => value === status).length,
  })).filter((entry) => entry.count > 0);

  const summary = counts
    .map((entry) => `${entry.count} ${WORK_ITEM_STATUS_LABELS[entry.status].toLowerCase()}`)
    .join(", ");

  return (
    <div className="flex flex-col gap-3">
      <div
        role="img"
        aria-label={`Estado de las ${total} partidas: ${summary}`}
        className="flex h-3 w-full gap-0.5 overflow-hidden rounded-full"
      >
        {counts.map((entry) => (
          <span
            key={entry.status}
            className="h-full"
            style={{
              width: `${(entry.count / total) * 100}%`,
              backgroundColor: STATUS_TONE_HEX[WORK_ITEM_STATUS_TONES[entry.status]],
            }}
          />
        ))}
      </div>

      <ul className="flex flex-wrap gap-x-5 gap-y-1.5 text-sm text-content">
        {counts.map((entry) => (
          <li key={entry.status} className="flex items-center gap-2">
            <span
              aria-hidden
              className="h-2.5 w-2.5 rounded-full"
              style={{ backgroundColor: STATUS_TONE_HEX[WORK_ITEM_STATUS_TONES[entry.status]] }}
            />
            <span className="tabular font-semibold text-content-strong">{entry.count}</span>
            {WORK_ITEM_STATUS_LABELS[entry.status].toLowerCase()}
          </li>
        ))}
      </ul>
    </div>
  );
}
