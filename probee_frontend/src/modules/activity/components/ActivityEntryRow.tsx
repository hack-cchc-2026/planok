"use client";

import { Bot, ChevronDown, Monitor, PlugZap, type LucideIcon } from "lucide-react";
import { useId, useState } from "react";

import { cn } from "@/shared/lib/utils";
import { Avatar, Badge } from "@/shared/ui";
import type { ActivityEntry, ModuleKey } from "@/types";

import { CHANNEL_COLORS, CHANNEL_LABELS, MODULE_LABELS, STATUS_LABELS, STATUS_TONES } from "../lib/activity-labels";
import { getUsage } from "../lib/activity-usage";
import { UsageDetail } from "./ActivityUsage";

const CHANNEL_ICONS: Record<ActivityEntry["channel"], LucideIcon> = {
  web: Monitor,
  assistant: Bot,
  mcp: PlugZap,
};

const timeFormatter = new Intl.DateTimeFormat("es-CL", {
  hour: "2-digit",
  minute: "2-digit",
  hour12: false,
  timeZone: "America/Santiago",
});

interface ActivityEntryRowProps {
  entry: ActivityEntry;
  showPerson: boolean;
}

export function ActivityEntryRow({ entry, showPerson }: ActivityEntryRowProps) {
  const [isExpanded, setIsExpanded] = useState(false);
  const detailsId = useId();
  const ChannelIcon = CHANNEL_ICONS[entry.channel];
  const usage = getUsage(entry.details);
  const details = Object.entries(entry.details).filter(([key]) => key !== "usage");
  const moduleLabel = entry.module ? MODULE_LABELS[entry.module as ModuleKey] ?? entry.module : null;

  return (
    <li className="group relative flex gap-3 pb-3 last:pb-0 sm:gap-4">
      <span aria-hidden className="absolute bottom-0 left-[1.125rem] top-10 w-px bg-line/15 group-last:hidden" />
      <span
        className="relative z-10 mt-1.5 flex h-9 w-9 shrink-0 items-center justify-center rounded-full text-white shadow-button"
        style={{ backgroundColor: CHANNEL_COLORS[entry.channel] }}
        title={CHANNEL_LABELS[entry.channel]}
      >
        <ChannelIcon className="h-[18px] w-[18px]" aria-hidden />
      </span>
      <div className="flex min-w-0 flex-1 flex-col gap-2 rounded-2xl border border-line/[0.08] bg-surface px-4 py-3 shadow-card">
        <div className="flex flex-col gap-2 lg:flex-row lg:items-center lg:gap-4">
          <div className="flex min-w-0 items-start justify-between gap-3 lg:flex-1">
            <p className="min-w-0 text-base font-medium text-content-strong md:text-sm">{entry.summary}</p>
            <time dateTime={entry.createdAt} className="tabular shrink-0 text-sm text-content-muted lg:hidden">
              {timeFormatter.format(new Date(entry.createdAt))}
            </time>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            {showPerson && (
              <span className="mr-1 flex items-center gap-2 text-sm text-content">
                <Avatar name={entry.userName} className="h-7 w-7" />
                {entry.userName}
              </span>
            )}
            <Badge tone="neutral">{CHANNEL_LABELS[entry.channel]}</Badge>
            {moduleLabel && <Badge tone="brand">{moduleLabel}</Badge>}
            {entry.status !== "success" && (
              <Badge tone={STATUS_TONES[entry.status]}>{STATUS_LABELS[entry.status]}</Badge>
            )}
            {details.length > 0 && (
              <button
                type="button"
                aria-expanded={isExpanded}
                aria-controls={detailsId}
                onClick={() => setIsExpanded((current) => !current)}
                className="inline-flex min-h-11 items-center gap-1 rounded-lg px-2 text-sm font-medium text-content-muted outline-none hover:bg-hover/[0.05] hover:text-content-strong focus-visible:outline-2 focus-visible:outline-accent lg:min-h-9"
              >
                {isExpanded ? "Ocultar detalle" : "Ver detalle"}
                <ChevronDown className={cn("h-4 w-4 transition-transform", isExpanded && "rotate-180")} aria-hidden />
              </button>
            )}
          </div>
          <time dateTime={entry.createdAt} className="tabular hidden w-12 shrink-0 text-right text-sm text-content-muted lg:block">
            {timeFormatter.format(new Date(entry.createdAt))}
          </time>
        </div>
        {usage && <UsageDetail usage={usage} />}
        {isExpanded && (
          <dl id={detailsId} className="grid gap-x-4 gap-y-1.5 rounded-xl bg-canvas p-3 text-sm sm:grid-cols-[auto_1fr]">
            {details.map(([key, value]) => (
              <div key={key} className="contents">
                <dt className="font-mono text-content-muted">{key}</dt>
                <dd className="min-w-0 break-words font-mono text-content-strong">
                  {typeof value === "string" ? value : JSON.stringify(value)}
                </dd>
              </div>
            ))}
          </dl>
        )}
      </div>
    </li>
  );
}
