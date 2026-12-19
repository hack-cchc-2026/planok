"use client";

import { FileText } from "lucide-react";

import { EmptyState, ErrorState, PageSkeleton } from "@/shared/ui";

import { useReportData } from "../hooks";
import { isReportEmpty } from "../lib";
import { ReportBackingEvidence } from "./ReportBackingEvidence";
import { ReportCurve } from "./ReportCurve";
import { ReportFindings } from "./ReportFindings";
import { ReportFooterNote } from "./ReportFooterNote";
import { ReportHeader } from "./ReportHeader";
import { ReportLateItems } from "./ReportLateItems";
import { ReportPage } from "./ReportPage";
import { ReportStatusCounts } from "./ReportStatusCounts";
import { ReportSummary } from "./ReportSummary";
import { ReportToolbar } from "./ReportToolbar";
import { ReportZones } from "./ReportZones";

export function ReportContent() {
  const { data: report, error, isLoading, reload } = useReportData();

  if (isLoading)
    return <PageSkeleton />;

  if (error)
    return <ErrorState message={error} onRetry={reload} />;

  if (!report)
    return null;

  if (isReportEmpty(report)) {
    return (
      <EmptyState
        icon={FileText}
        title="Sin partidas para informar"
        message="El informe se arma cuando el proyecto tiene partidas en el plan."
      />
    );
  }

  return (
    <div className="mx-auto flex w-full max-w-[860px] flex-col gap-6 p-4 print:max-w-none print:gap-0 print:p-0 md:p-8">
      <ReportToolbar />
      <ReportPage label="Página 1: resumen">
        <ReportHeader
          projectName={report.projectName}
          simulatedToday={report.simulatedToday}
          generatedBy={report.generatedBy}
        />
        <ReportSummary report={report} />
        <ReportCurve curve={report.curve} today={report.simulatedToday} />
        <ReportZones zones={report.zones} />
        <ReportStatusCounts statusCounts={report.statusCounts} />
      </ReportPage>
      <ReportPage label="Página 2: respaldo" startsOnNewPage>
        <ReportLateItems lateWorkItems={report.lateWorkItems} statusNotes={report.statusNotes} zones={report.zones} />
        <ReportFindings findings={report.findings} />
        <ReportBackingEvidence backingEvidences={report.backingEvidences} />
        <ReportFooterNote simulatedToday={report.simulatedToday} />
      </ReportPage>
    </div>
  );
}
