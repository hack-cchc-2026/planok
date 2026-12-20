"use client";

import { useProjectSelectionContext } from "@/shared/lib/project-selection";
import { Card } from "@/shared/ui";
import type { ImportBudget, ImportProject } from "@/types";

import { ModelOriginBadge } from "./ModelOriginBadge";
import { INPUT_CLASS, LABEL_CLASS } from "./styles";

type TextField = "name" | "address" | "ownerName" | "contractorName" | "contractMode" | "currency";
type DateField = "startDate" | "endDate" | "cutoffDate";
type NumberField = "retentionPct" | "ufValue" | "vatPct" | "overheadPct" | "profitPct" | "contractAmount";

const TEXT_FIELDS: [TextField, string][] = [
  ["name", "Nombre"],
  ["address", "Dirección"],
  ["ownerName", "Mandante"],
  ["contractorName", "Constructora"],
  ["contractMode", "Modalidad de contrato"],
  ["currency", "Moneda"],
];
const DATE_FIELDS: [DateField, string][] = [
  ["startDate", "Inicio de obra"],
  ["endDate", "Término de obra"],
  ["cutoffDate", "Fecha de corte"],
];
/** Montos: sin el permiso «Presupuesto y pagos: ver» no se muestran (el servidor no los envía). */
const AMOUNT_FIELDS: NumberField[] = ["contractAmount", "ufValue"];
const NUMBER_FIELDS: [NumberField, string][] = [
  ["contractAmount", "Monto del contrato"],
  ["ufValue", "Valor UF ($)"],
  ["retentionPct", "Retención (%)"],
  ["overheadPct", "Gastos generales (%)"],
  ["profitPct", "Utilidades (%)"],
  ["vatPct", "IVA (%)"],
];

const amountFormatter = new Intl.NumberFormat("es-CL", { maximumFractionDigits: 2 });

/** Sin permiso para ver el presupuesto, el servidor no envía los montos. */
function formatAmount(amount: number | null): string {
  return amount === null ? "—" : amountFormatter.format(amount);
}

interface ProjectStepProps {
  project: ImportProject;
  sources: Record<string, string>;
  /** Campos que leyó el asistente. */
  modelFields?: string[];
  budget: ImportBudget | null;
  onChange: (project: ImportProject) => void;
}

function Source({ field, sources, modelFields }: { field: string; sources: Record<string, string>; modelFields: string[] }) {
  const source = sources[field];
  const page = source?.match(/página (\d+)/)?.[1];

  return (
    <p className="flex min-w-0 items-center gap-1.5 text-xs text-content-muted">
      {modelFields.includes(field) && <ModelOriginBadge page={page ? Number(page) : null} source={source} />}
      <span className="truncate" title={source}>{source ? `Origen: ${source}` : "Sin dato en los documentos"}</span>
    </p>
  );
}

export function ProjectStep({ project, sources, modelFields = [], budget, onChange }: ProjectStepProps) {
  const canSeeAmounts = useProjectSelectionContext()?.canSeeAmounts ?? false;
  const numberFields = canSeeAmounts ? NUMBER_FIELDS : NUMBER_FIELDS.filter(([field]) => !AMOUNT_FIELDS.includes(field));

  function update<K extends keyof ImportProject>(field: K, value: ImportProject[K]) {
    onChange({ ...project, [field]: value });
  }

  return (
    <div className="flex flex-col gap-4">
      <Card className="flex flex-col gap-5 p-5">
        <div className="flex flex-col gap-1">
          <h2 className="text-lg font-semibold text-content-strong">2. Revisa el proyecto y el contrato</h2>
          <p className="text-sm text-content-muted">Bajo cada dato se indica el archivo, la hoja o la fila de donde salió.</p>
        </div>

        <div className="grid gap-4 md:grid-cols-2">
          {TEXT_FIELDS.map(([field, label]) => (
            <div key={field} className="flex flex-col gap-1.5">
              <label htmlFor={`import-${field}`} className={LABEL_CLASS}>{label}</label>
              <input
                id={`import-${field}`}
                value={project[field] ?? ""}
                onChange={(event) => update(field, event.target.value || null)}
                className={INPUT_CLASS}
              />
              <Source field={field} sources={sources} modelFields={modelFields} />
            </div>
          ))}
          {DATE_FIELDS.map(([field, label]) => (
            <div key={field} className="flex flex-col gap-1.5">
              <label htmlFor={`import-${field}`} className={LABEL_CLASS}>{label}</label>
              <input
                id={`import-${field}`}
                type="date"
                value={project[field] ?? ""}
                onChange={(event) => update(field, event.target.value || null)}
                className={INPUT_CLASS}
              />
              <Source field={field} sources={sources} modelFields={modelFields} />
            </div>
          ))}
          {numberFields.map(([field, label]) => (
            <div key={field} className="flex flex-col gap-1.5">
              <label htmlFor={`import-${field}`} className={LABEL_CLASS}>{label}</label>
              <input
                id={`import-${field}`}
                type="number"
                min={0}
                step="any"
                value={project[field] ?? ""}
                onChange={(event) => update(field, event.target.value === "" ? null : Number(event.target.value))}
                className={INPUT_CLASS}
              />
              <Source field={field} sources={sources} modelFields={modelFields} />
            </div>
          ))}
        </div>
      </Card>

      <Card className="flex flex-col gap-3 p-5">
        <h3 className="text-base font-semibold text-content-strong">Presupuesto</h3>
        {budget
          ? (
              <>
                <p className="text-sm text-content-muted">
                  {`${budget.readByModel ? `PDF transcrito por el asistente: ${budget.itemCount} líneas, revisa los montos contra el PDF.` : `Hoja ${budget.sheetName}: ${budget.itemCount} líneas.`} `}
                  {budget.directCost === null
                    ? "No tienes permiso para ver los montos del presupuesto; las partidas muestran su peso en porcentaje."
                    : "Los montos solo se muestran en este paso; las partidas muestran su peso en porcentaje."}
                </p>
                <div className="overflow-x-auto">
                  <table className="w-full min-w-[520px] text-left text-sm">
                    <thead className="text-content-muted">
                      <tr>
                        <th className="py-1.5 pr-3 font-medium">Capítulo</th>
                        <th className="py-1.5 pr-3 text-right font-medium">Costo directo</th>
                        <th className="py-1.5 text-right font-medium">Partidas de pago</th>
                      </tr>
                    </thead>
                    <tbody>
                      {budget.chapters.map((chapter) => (
                        <tr key={chapter.code} className="border-t border-line/[0.06]">
                          <td className="py-1.5 pr-3">
                            {`${chapter.code}. ${chapter.name}`}
                            {chapter.readByModel && <ModelOriginBadge page={chapter.page} source={chapter.source} className="ml-2" />}
                          </td>
                          <td className="tabular py-1.5 pr-3 text-right">{formatAmount(chapter.directCost)}</td>
                          <td className="tabular py-1.5 text-right">{chapter.paymentItemCount}</td>
                        </tr>
                      ))}
                      <tr className="border-t border-line/15 font-semibold">
                        <td className="py-1.5 pr-3">Costo directo total</td>
                        <td className="tabular py-1.5 pr-3 text-right">{formatAmount(budget.directCost)}</td>
                        <td />
                      </tr>
                    </tbody>
                  </table>
                </div>
              </>
            )
          : <p className="text-sm text-content-muted">No se cargó presupuesto: los pesos se reparten según la duración de cada actividad.</p>}
      </Card>
    </div>
  );
}
