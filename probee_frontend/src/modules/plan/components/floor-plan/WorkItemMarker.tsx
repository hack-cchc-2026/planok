import type { WorkItemStatus, WorkItemStatusNote } from "@/types";

import { describeWorkItemStatus, STATUS_TONE_HEX, WORK_ITEM_STATUS_TONES } from "@/shared/lib/constants";

interface WorkItemMarkerProps {
  workItemId: string;
  name: string;
  status: WorkItemStatus;
  statusNotes?: readonly WorkItemStatusNote[];
  x: number;
  y: number;
  isSelected: boolean;
  isDimmed: boolean;
  labelSide: "left" | "right";
  onSelect: (workItemId: string) => void;
}

function MarkerGlyph({ status, color }: { status: WorkItemStatus; color: string }) {
  const strokeProps = {
    fill: "none",
    stroke: color,
    strokeWidth: 2.6,
    strokeLinecap: "round" as const,
    strokeLinejoin: "round" as const,
  };

  if (status === "cumplida")
    return <path d="M-5.5 0.5L-1.5 4.5L6 -4" {...strokeProps} />;

  if (status === "atrasada") {
    return (
      <g {...strokeProps}>
        <circle r={6.5} strokeWidth={2.2} />
        <path d="M0 -3.4V0.4L2.8 2" strokeWidth={2.2} />
      </g>
    );
  }

  if (status === "en_revision") {
    return (
      <g {...strokeProps} strokeWidth={2.2}>
        <path d="M-7 0C-4 -5 4 -5 7 0C4 5 -4 5 -7 0Z" />
        <circle r={2.2} fill={color} />
      </g>
    );
  }

  if (status === "observada") {
    return (
      <g {...strokeProps}>
        <path d="M0 -5.5V1" />
        <circle cy={5} r={0.9} fill={color} />
      </g>
    );
  }

  return <circle r={4.2} {...strokeProps} strokeWidth={2.2} strokeDasharray="2.4 2.6" />;
}

export function WorkItemMarker({
  workItemId,
  name,
  status,
  statusNotes,
  x,
  y,
  isSelected,
  isDimmed,
  labelSide,
  onSelect,
}: WorkItemMarkerProps) {
  const color = STATUS_TONE_HEX[WORK_ITEM_STATUS_TONES[status]];
  const statusLabel = describeWorkItemStatus(status, statusNotes);

  return (
    <g
      role="button"
      tabIndex={0}
      aria-pressed={isSelected}
      aria-label={`${name}: ${statusLabel}`}
      transform={`translate(${x} ${y})`}
      onClick={(event) => {
        event.stopPropagation();
        onSelect(workItemId);
      }}
      onKeyDown={(event) => {
        if (event.key === "Enter" || event.key === " ") {
          event.preventDefault();
          event.stopPropagation();
          onSelect(workItemId);
        }
      }}
      opacity={isDimmed ? 0.22 : 1}
      className="group cursor-pointer outline-none transition-opacity duration-200"
    >
      <title>{`${name} · ${statusLabel}`}</title>

      {isSelected && (
        <circle r={20} fill={color} fillOpacity={0.35} className="origin-center animate-pulse-ring [transform-box:fill-box]" />
      )}

      <circle r={isSelected ? 21 : 18} fill="#fff" stroke={color} strokeWidth={isSelected ? 4 : 3} className="transition-[r] duration-150 group-hover:[r:21px] group-focus-visible:[r:21px]" style={{ filter: "drop-shadow(0 3px 5px rgba(15,23,42,0.28))" }} />
      <MarkerGlyph status={status} color={color} />

      <text
        x={labelSide === "right" ? 27 : -27}
        y={5}
        fontSize={14}
        fontWeight={700}
        textAnchor={labelSide === "right" ? "start" : "end"}
        fill="#0f172a"
        stroke="#fff"
        strokeWidth={4}
        paintOrder="stroke"
        strokeLinejoin="round"
      >
        {workItemId}
      </text>
    </g>
  );
}
