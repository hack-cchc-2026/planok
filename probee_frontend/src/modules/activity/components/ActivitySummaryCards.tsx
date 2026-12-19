import { Activity, ShieldAlert, Users } from "lucide-react";

import { Card } from "@/shared/ui";

import { CHANNEL_COLORS, CHANNEL_LABELS } from "../lib/activity-labels";
import type { ActivitySummary } from "../lib/summarize-activity";

const CHANNEL_ORDER = ["web", "assistant", "mcp"] as const;

interface ActivitySummaryCardsProps {
  summary: ActivitySummary;
  canSeeEveryone: boolean;
}

export function ActivitySummaryCards({ summary, canSeeEveryone }: ActivitySummaryCardsProps) {
  return (
    <div className="grid grid-cols-2 gap-4 md:grid-cols-3 md:gap-6">
      <Card className="flex flex-col gap-2 p-4 md:gap-4 md:p-5">
        <div className="flex items-center gap-3">
          <span className="hidden h-10 w-10 shrink-0 items-center md:flex justify-center rounded-xl bg-brand-50 text-brand-700 ring-1 ring-inset ring-brand-600/15">
            <Activity className="h-5 w-5" aria-hidden />
          </span>
          <h2 className="text-base font-semibold text-content-strong">Acciones</h2>
        </div>
        <p className="tabular text-2xl font-semibold tracking-tight text-content-strong md:text-3xl">{summary.total}</p>
        <p className="text-sm text-content-muted">En la actividad cargada.</p>
      </Card>
      <Card className="order-last col-span-2 flex flex-col gap-3 p-4 md:order-none md:col-span-1 md:gap-4 md:p-5">
        <h2 className="text-base font-semibold text-content-strong">Por canal</h2>
        <div
          role="img"
          aria-label={CHANNEL_ORDER.map((channel) => `${CHANNEL_LABELS[channel]} ${summary.byChannel[channel]}`).join(", ")}
          className="flex h-3 w-full gap-0.5 overflow-hidden rounded-full bg-slate-100"
        >
          {CHANNEL_ORDER.filter((channel) => summary.byChannel[channel] > 0).map((channel) => (
            <span
              key={channel}
              className="h-full"
              style={{
                width: `${(summary.byChannel[channel] / Math.max(summary.total, 1)) * 100}%`,
                backgroundColor: CHANNEL_COLORS[channel],
              }}
            />
          ))}
        </div>
        <ul className="flex flex-col gap-2">
          {CHANNEL_ORDER.map((channel) => (
            <li key={channel} className="flex items-center justify-between text-base md:text-sm">
              <span className="flex items-center gap-2 text-content">
                <span aria-hidden className="h-2.5 w-2.5 rounded-full" style={{ backgroundColor: CHANNEL_COLORS[channel] }} />
                {CHANNEL_LABELS[channel]}
              </span>
              <span className="tabular font-semibold text-content-strong">{summary.byChannel[channel]}</span>
            </li>
          ))}
        </ul>
      </Card>
      <Card className="flex flex-col gap-2 p-4 md:gap-4 md:p-5">
        <div className="flex items-center gap-3">
          <span className="hidden h-10 w-10 shrink-0 items-center md:flex justify-center rounded-xl bg-slate-100 text-slate-700 ring-1 ring-inset ring-slate-500/20">
            {canSeeEveryone ? <Users className="h-5 w-5" aria-hidden /> : <ShieldAlert className="h-5 w-5" aria-hidden />}
          </span>
          <h2 className="text-base font-semibold text-content-strong">
            {canSeeEveryone ? "Personas activas" : "Sin completar"}
          </h2>
        </div>
        <p className="tabular text-2xl font-semibold tracking-tight text-content-strong md:text-3xl">
          {canSeeEveryone ? summary.people : summary.issues}
        </p>
        <p className="text-sm text-content-muted">
          {canSeeEveryone
            ? `${summary.issues} ${summary.issues === 1 ? "acción quedó" : "acciones quedaron"} sin permiso o con error.`
            : "Acciones sin permiso o con error."}
        </p>
      </Card>
    </div>
  );
}
