import { formatLongDate } from "@/shared/lib/format";
import { BrandMark } from "@/shared/ui";

interface ReportHeaderProps {
  projectName: string;
  simulatedToday: string;
  generatedBy: string;
}

export function ReportHeader({ projectName, simulatedToday, generatedBy }: ReportHeaderProps) {
  return (
    <header className="flex flex-col gap-3 border-b border-line/15 pb-4 print:gap-1 print:pb-2">
      <div className="flex items-center gap-2">
        <BrandMark showName={false} />
        <p className="text-base font-semibold text-content-muted print:text-xs md:text-sm">Probee · Informe de avance</p>
      </div>
      <h1 className="text-2xl font-semibold tracking-tight text-content-strong print:text-xl">{projectName}</h1>
      <dl className="flex flex-col gap-1 text-base text-content print:flex-row print:gap-6 print:text-xs md:flex-row md:gap-6 md:text-sm">
        <div className="flex gap-1.5">
          <dt className="text-content-muted">Fecha del informe:</dt>
          <dd className="font-medium text-content-strong">{formatLongDate(simulatedToday)}</dd>
        </div>
        <div className="flex gap-1.5">
          <dt className="text-content-muted">Generado por:</dt>
          <dd className="font-medium text-content-strong">{generatedBy}</dd>
        </div>
      </dl>
    </header>
  );
}
