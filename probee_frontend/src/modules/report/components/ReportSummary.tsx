import { TrendingDown, TrendingUp } from "lucide-react";

import { formatDecimal } from "@/shared/lib/format";
import { cn } from "@/shared/lib/utils";
import { ProgressBar } from "@/shared/ui";
import type { Report } from "@/types";

import { describeDeviation, formatDeviationPoints } from "../lib";
import { ReportSection } from "./ReportSection";

interface ReportSummaryProps {
  report: Report;
}

export function ReportSummary({ report }: ReportSummaryProps) {
  const isBehind = report.deviationPoints < 0;
  const TrendIcon = isBehind ? TrendingDown : TrendingUp;
  const deviationColor = isBehind ? "text-red-700" : "text-emerald-700";

  return (
    <ReportSection title="Avance plan contra real">
      <div className="flex items-center gap-2">
        <TrendIcon className={cn("h-5 w-5 shrink-0", deviationColor)} aria-hidden />
        <p className={cn("text-lg font-semibold print:text-sm md:text-base", deviationColor)}>
          {describeDeviation(report.deviationPoints)}
        </p>
      </div>
      <div className="flex flex-col gap-2 print:gap-1">
        <div className="flex items-baseline justify-between">
          <span className="text-base font-medium text-content-muted print:text-xs md:text-sm">Avance real</span>
          <span className="tabular text-3xl font-semibold text-content-strong print:text-2xl">
            {`${formatDecimal(report.actualProgress)} %`}
          </span>
        </div>
        <ProgressBar
          value={report.actualProgress}
          plannedValue={report.plannedProgress}
          label="Avance real frente al plan"
          tone={isBehind ? "danger" : "success"}
          className="h-3 print:h-2.5"
        />
        <p className="text-base text-content-muted print:text-[11px] md:text-sm">
          {`La marca oscura indica el plan: ${formatDecimal(report.plannedProgress)} %.`}
        </p>
      </div>
      <dl className="grid grid-cols-3 gap-2">
        <div className="flex flex-col gap-1 rounded-xl bg-canvas p-3 print:p-2">
          <dt className="text-base text-content-muted print:text-[11px] md:text-sm">Plan</dt>
          <dd className="tabular text-xl font-semibold text-content-strong print:text-base">
            {`${formatDecimal(report.plannedProgress)} %`}
          </dd>
        </div>
        <div className="flex flex-col gap-1 rounded-xl bg-canvas p-3 print:p-2">
          <dt className="text-base text-content-muted print:text-[11px] md:text-sm">Desvío</dt>
          <dd className={cn("tabular whitespace-nowrap text-xl font-semibold print:text-base", deviationColor)}>
            {formatDeviationPoints(report.deviationPoints)}
          </dd>
        </div>
        <div className="flex flex-col gap-1 rounded-xl bg-canvas p-3 print:p-2">
          <dt className="text-base text-content-muted print:text-[11px] md:text-sm">Desfase</dt>
          <dd className="tabular whitespace-nowrap text-xl font-semibold text-content-strong print:text-base">
            {`${formatDecimal(report.deviationDays)} d`}
          </dd>
        </div>
      </dl>
    </ReportSection>
  );
}
