import { formatLongDate } from "@/shared/lib/format";

interface ReportFooterNoteProps {
  today: string;
}

export function ReportFooterNote({ today }: ReportFooterNoteProps) {
  return (
    <footer className="col-span-full border-t border-line/15 pt-3 text-base text-content-muted print:pt-2 print:text-[11px] md:text-sm">
      {`Este informe se calculó con los datos al momento de generarlo, con fecha de trabajo ${formatLongDate(today)}.`}
    </footer>
  );
}
