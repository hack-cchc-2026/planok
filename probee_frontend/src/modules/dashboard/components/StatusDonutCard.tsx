"use client";

import { Cell, Pie, PieChart, ResponsiveContainer } from "recharts";

import { WORK_ITEM_STATUS_LABELS } from "@/shared/lib/constants";
import { Card, CardHeader } from "@/shared/ui";
import type { WorkItemStatus } from "@/types";

import { countWorkItemStatuses, STATUS_CHART_COLORS } from "../lib";

interface StatusDonutCardProps {
  statuses: Record<string, WorkItemStatus>;
}

export function StatusDonutCard({ statuses }: StatusDonutCardProps) {
  const counts = countWorkItemStatuses(statuses);
  const total = Object.keys(statuses).length;
  const summary = counts
    .map((entry) => `${entry.count} ${WORK_ITEM_STATUS_LABELS[entry.status].toLowerCase()}`)
    .join(", ");

  return (
    <Card className="flex flex-col">
      <CardHeader title="Partidas por estado" description={`${total} partidas en total.`} />
      <div className="flex flex-1 flex-col items-center gap-5 p-5 sm:flex-row xl:flex-col 2xl:flex-row">
        <div role="img" aria-label={`Estado de las ${total} partidas: ${summary}`} className="relative h-44 w-44 shrink-0">
          <ResponsiveContainer width="100%" height="100%">
            <PieChart>
              <Pie
                data={counts}
                dataKey="count"
                nameKey="status"
                innerRadius="62%"
                outerRadius="100%"
                paddingAngle={2}
                stroke="none"
                isAnimationActive={false}
              >
                {counts.map((entry) => (
                  <Cell key={entry.status} fill={STATUS_CHART_COLORS[entry.status]} />
                ))}
              </Pie>
            </PieChart>
          </ResponsiveContainer>
          <span className="absolute inset-0 flex flex-col items-center justify-center">
            <span className="tabular text-3xl font-semibold text-content-strong">{total}</span>
            <span className="text-sm text-content-muted">partidas</span>
          </span>
        </div>
        <ul className="flex w-full flex-col gap-2">
          {counts.map((entry) => (
            <li key={entry.status} className="flex items-center justify-between gap-3 text-base md:text-sm">
              <span className="flex items-center gap-2 text-content">
                <span aria-hidden className="h-2.5 w-2.5 rounded-full" style={{ backgroundColor: STATUS_CHART_COLORS[entry.status] }} />
                {WORK_ITEM_STATUS_LABELS[entry.status]}
              </span>
              <span className="tabular font-semibold text-content-strong">{entry.count}</span>
            </li>
          ))}
        </ul>
      </div>
    </Card>
  );
}
