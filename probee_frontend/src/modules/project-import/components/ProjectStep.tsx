"use client";

import { useProjectSelectionContext } from "@/shared/lib/project-selection";
import type { ImportBudget, ImportProject } from "@/types";

import { BudgetTable } from "./BudgetTable";
import { ProjectField } from "./ProjectField";
import { SECTION_TITLE_CLASS } from "./styles";
import { StepCard } from "./StepCard";

type TextField = "name" | "address" | "ownerName" | "contractorName" | "contractMode" | "currency";
type DateField = "startDate" | "endDate" | "cutoffDate";
type NumberField = "retentionPct" | "ufValue" | "vatPct" | "overheadPct" | "profitPct" | "contractAmount";

interface FieldDefinition<TField extends string> {
  field: TField;
  label: string;
  suffix?: string;
  isWide?: boolean;
}

const PROJECT_FIELDS: FieldDefinition<TextField>[] = [
  { field: "name", label: "Nombre", isWide: true },
  { field: "address", label: "Dirección", isWide: true },
];

const CONTRACT_FIELDS: FieldDefinition<TextField>[] = [
  { field: "ownerName", label: "Mandante" },
  { field: "contractorName", label: "Constructora" },
  { field: "contractMode", label: "Modalidad de contrato" },
  { field: "currency", label: "Moneda" },
];

const DATE_FIELDS: FieldDefinition<DateField>[] = [
  { field: "startDate", label: "Inicio de obra" },
  { field: "endDate", label: "Término de obra" },
  { field: "cutoffDate", label: "Fecha de corte" },
];

const AMOUNT_FIELDS: NumberField[] = ["contractAmount", "ufValue"];

const NUMBER_FIELDS: FieldDefinition<NumberField>[] = [
  { field: "contractAmount", label: "Monto del contrato", suffix: "$" },
  { field: "ufValue", label: "Valor UF ($)", suffix: "$" },
  { field: "retentionPct", label: "Retención (%)", suffix: "%" },
  { field: "overheadPct", label: "Gastos generales (%)", suffix: "%" },
  { field: "profitPct", label: "Utilidades (%)", suffix: "%" },
  { field: "vatPct", label: "IVA (%)", suffix: "%" },
];

interface ProjectStepProps {
  project: ImportProject;
  sources: Record<string, string>;
  modelFields?: string[];
  budget: ImportBudget | null;
  onChange: (project: ImportProject) => void;
}

export function ProjectStep({ project, sources, modelFields = [], budget, onChange }: ProjectStepProps) {
  const canSeeAmounts = useProjectSelectionContext()?.canSeeAmounts ?? false;
  const numberFields = canSeeAmounts ? NUMBER_FIELDS : NUMBER_FIELDS.filter(({ field }) => !AMOUNT_FIELDS.includes(field));
  const sourceProps = { sources, modelFields };

  function update<K extends keyof ImportProject>(field: K, value: ImportProject[K]) {
    onChange({ ...project, [field]: value });
  }

  const textSections: Array<[string, FieldDefinition<TextField>[]]> = [
    ["Proyecto", PROJECT_FIELDS],
    ["Contrato", CONTRACT_FIELDS],
  ];

  return (
    <div className="grid min-w-0 gap-4 md:gap-6 2xl:grid-cols-[minmax(0,3fr)_minmax(0,2fr)]">
      <StepCard
        title="2. Revisa el proyecto y el contrato"
        description="Bajo cada dato se indica el archivo, la hoja o la fila de donde salió."
      >
        {textSections.map(([sectionTitle, fields]) => (
          <fieldset key={sectionTitle} className="flex min-w-0 flex-col gap-3">
            <legend className={`${SECTION_TITLE_CLASS} mb-3`}>{sectionTitle}</legend>
            <div className="grid gap-x-4 gap-y-4 sm:grid-cols-2">
              {fields.map(({ field, label, isWide }) => (
                <ProjectField
                  key={field}
                  field={field}
                  label={label}
                  isWide={isWide}
                  value={project[field] ?? ""}
                  onChange={(value) => update(field, value || null)}
                  {...sourceProps}
                />
              ))}
            </div>
          </fieldset>
        ))}
        <fieldset className="flex min-w-0 flex-col gap-3 border-t border-line/[0.07] pt-5">
          <legend className={`${SECTION_TITLE_CLASS} float-left mb-3 w-full`}>Plazos</legend>
          <div className="grid gap-x-4 gap-y-4 sm:grid-cols-3">
            {DATE_FIELDS.map(({ field, label }) => (
              <ProjectField
                key={field}
                field={field}
                label={label}
                type="date"
                value={project[field] ?? ""}
                onChange={(value) => update(field, value || null)}
                {...sourceProps}
              />
            ))}
          </div>
        </fieldset>
        <fieldset className="flex min-w-0 flex-col gap-3 border-t border-line/[0.07] pt-5">
          <legend className={`${SECTION_TITLE_CLASS} float-left mb-3 w-full`}>Montos y porcentajes</legend>
          <div className="grid gap-x-4 gap-y-4 sm:grid-cols-2 lg:grid-cols-3">
            {numberFields.map(({ field, label, suffix }) => (
              <ProjectField
                key={field}
                field={field}
                label={label}
                type="number"
                suffix={suffix}
                value={project[field] ?? ""}
                onChange={(value) => update(field, value === "" ? null : Number(value))}
                {...sourceProps}
              />
            ))}
          </div>
        </fieldset>
      </StepCard>
      <BudgetTable budget={budget} />
    </div>
  );
}
