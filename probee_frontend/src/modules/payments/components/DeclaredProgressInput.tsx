"use client";

import { useState } from "react";

import { useDataSource } from "@/shared/lib/data-source";
import { useToast } from "@/shared/ui/toast";
import type { PaymentStatementLine } from "@/types";

import { parseDeclaredPct } from "../lib";

interface DeclaredProgressInputProps {
  statementNumber: number;
  line: PaymentStatementLine;
}

/** El avance declarado de una partida, editable mientras el estado de pago es un borrador u observado. */
export function DeclaredProgressInput({ statementNumber, line }: DeclaredProgressInputProps) {
  const dataSource = useDataSource();
  const { showToast } = useToast();
  const initial = line.declaredPct === null ? "" : String(line.declaredPct).replace(".", ",");
  const [value, setValue] = useState(initial);
  const [isSaving, setIsSaving] = useState(false);

  async function save() {
    if (value === initial)
      return;

    const declaredPct = parseDeclaredPct(value);
    if (declaredPct === null) {
      showToast({ title: "El avance declarado debe ser un número de 0 a 100", tone: "error" });
      setValue(initial);
      return;
    }

    setIsSaving(true);
    try {
      await dataSource.updateDeclaredProgress(statementNumber, line.workItemId, declaredPct);
    }
    catch (caughtError) {
      setValue(initial);
      showToast({
        title: "No se pudo cambiar el avance declarado",
        message: caughtError instanceof Error ? caughtError.message : undefined,
        tone: "error",
      });
    }
    finally {
      setIsSaving(false);
    }
  }

  return (
    <span className="inline-flex items-center justify-end gap-1">
      <input
        aria-label={`Avance declarado de ${line.edtCode ?? ""} ${line.name}`.replace("  ", " ")}
        inputMode="decimal"
        value={value}
        disabled={isSaving}
        onChange={(event) => setValue(event.target.value)}
        onBlur={() => void save()}
        onKeyDown={(event) => {
          if (event.key === "Enter")
            event.currentTarget.blur();
        }}
        className="tabular h-8 w-16 rounded-lg border border-line/20 bg-surface px-2 text-right text-sm text-content-strong focus:border-brand-600 focus:outline-none print:hidden"
      />
      <span className="print:hidden">%</span>
      <span className="hidden print:inline">{value === "" ? "—" : `${value} %`}</span>
    </span>
  );
}
