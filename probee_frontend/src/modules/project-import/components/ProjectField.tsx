import { cn } from "@/shared/lib/utils";
import { DatePicker } from "@/shared/ui/date-picker";

import { ModelOriginBadge } from "./ModelOriginBadge";
import { INPUT_CLASS, LABEL_CLASS } from "./styles";

interface ProjectFieldProps {
  field: string;
  label: string;
  value: string | number;
  type?: "text" | "date" | "number";
  suffix?: string;
  isWide?: boolean;
  sources: Record<string, string>;
  modelFields: string[];
  onChange: (value: string) => void;
}

export function ProjectField({
  field,
  label,
  value,
  type = "text",
  suffix,
  isWide = false,
  sources,
  modelFields,
  onChange,
}: ProjectFieldProps) {
  const source = sources[field];
  const page = source?.match(/página (\d+)/)?.[1];
  const inputId = `import-${field}`;

  return (
    <div className={cn("flex min-w-0 flex-col gap-1.5", isWide && "sm:col-span-2")}>
      <label htmlFor={inputId} className={LABEL_CLASS}>{label}</label>
      {type === "date"
        ? (
            <DatePicker
              id={inputId}
              label={label}
              value={String(value)}
              onChange={onChange}
              className={INPUT_CLASS}
            />
          )
        : (
            <div className="relative">
              <input
                id={inputId}
                type={type}
                min={type === "number" ? 0 : undefined}
                step={type === "number" ? "any" : undefined}
                inputMode={type === "number" ? "decimal" : undefined}
                value={value}
                onChange={(event) => onChange(event.target.value)}
                className={cn(INPUT_CLASS, type === "number" && "tabular text-right", suffix && "pr-9")}
              />
              {suffix && (
                <span aria-hidden className="pointer-events-none absolute inset-y-0 right-3 flex items-center text-sm text-content-faint">
                  {suffix}
                </span>
              )}
            </div>
          )}
      <p className="flex min-w-0 items-center gap-1.5 text-sm text-content-faint">
        {modelFields.includes(field) && <ModelOriginBadge page={page ? Number(page) : null} source={source} />}
        <span className="truncate" title={source}>{source ? `Origen: ${source}` : "Sin dato en los documentos"}</span>
      </p>
    </div>
  );
}
