import { formatLongDate } from "@/shared/lib/format";

interface ReportFooterNoteProps {
  simulatedToday: string;
}

export function ReportFooterNote({ simulatedToday }: ReportFooterNoteProps) {
  return (
    <footer className="border-t border-line/15 pt-3 text-base text-content-muted print:pt-2 print:text-[11px] md:text-sm">
      {`Este informe se calculó con los datos al momento de generarlo, con fecha de trabajo ${formatLongDate(simulatedToday)}.`}
    </footer>
  );
}
