import { PrintButton } from "./PrintButton";

export function ReportToolbar() {
  return (
    <div className="flex flex-col gap-3 print:hidden md:flex-row md:items-center md:justify-between">
      <p className="text-base text-content-muted md:text-sm">
        Imprime el informe o guárdalo como PDF desde el diálogo del navegador. Cabe en dos páginas A4.
      </p>
      <PrintButton />
    </div>
  );
}
