import { PrintButton } from "./PrintButton";

export function ReportToolbar() {
  return (
    <div className="flex justify-end print:hidden">
      <PrintButton />
    </div>
  );
}
