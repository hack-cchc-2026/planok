"use client";

import { Gauge } from "lucide-react";
import { PolarAngleAxis, RadialBar, RadialBarChart, ResponsiveContainer } from "recharts";

import { STATUS_TONE_HEX } from "@/shared/lib/constants";
import { formatDecimal } from "@/shared/lib/format";
import type { Dashboard } from "@/types";

import { KpiCard } from "./KpiCard";

const PLAN_COLOR = "#cbd5e1";

interface ActualProgressCardProps {
  dashboard: Dashboard;
}

export function ActualProgressCard({ dashboard }: ActualProgressCardProps) {
  const isBehind = dashboard.deviationPoints < 0;
  const actualColor = STATUS_TONE_HEX[isBehind ? "danger" : "success"];
  const rings = [
    { name: "Plan", value: dashboard.plannedProgress, fill: PLAN_COLOR },
    { name: "Real", value: dashboard.actualProgress, fill: actualColor },
  ];

  return (
    <KpiCard icon={Gauge} label="Avance real" tone={isBehind ? "danger" : "success"}>
      <div className="flex flex-col items-center gap-4 sm:flex-row sm:gap-5 md:flex-col md:gap-4 xl:flex-row xl:gap-5">
        <div
          role="img"
          aria-label={`Avance real ${formatDecimal(dashboard.actualProgress)} %, plan ${formatDecimal(dashboard.plannedProgress)} %`}
          className="relative h-32 w-32 shrink-0"
        >
          <ResponsiveContainer width="100%" height="100%">
            <RadialBarChart data={rings} innerRadius="62%" outerRadius="100%" startAngle={90} endAngle={-270} barSize={10}>
              <PolarAngleAxis type="number" domain={[0, 100]} tick={false} />
              <RadialBar dataKey="value" background={{ fill: "#f1f5f9" }} cornerRadius={6} isAnimationActive={false} />
            </RadialBarChart>
          </ResponsiveContainer>
          <span className="tabular absolute inset-0 flex items-center justify-center text-2xl font-semibold tracking-tight text-content-strong">
            {`${formatDecimal(dashboard.actualProgress)} %`}
          </span>
        </div>
        <dl className="flex flex-col gap-3 whitespace-nowrap text-base md:text-sm">
          <div className="flex items-center gap-2">
            <span aria-hidden className="h-2.5 w-2.5 rounded-full" style={{ backgroundColor: actualColor }} />
            <dt className="text-content-muted">Real</dt>
            <dd className="tabular font-semibold text-content-strong">{`${formatDecimal(dashboard.actualProgress)} %`}</dd>
          </div>
          <div className="flex items-center gap-2">
            <span aria-hidden className="h-2.5 w-2.5 rounded-full" style={{ backgroundColor: PLAN_COLOR }} />
            <dt className="text-content-muted">Plan a hoy</dt>
            <dd className="tabular font-semibold text-content-strong">{`${formatDecimal(dashboard.plannedProgress)} %`}</dd>
          </div>
        </dl>
      </div>
    </KpiCard>
  );
}
