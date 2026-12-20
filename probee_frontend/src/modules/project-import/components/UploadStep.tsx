"use client";

import { FileSpreadsheet, FileText, Loader2, Map as MapIcon, Sparkles, Upload } from "lucide-react";
import { useState } from "react";

import { Button, Card } from "@/shared/ui";
import type { ProjectDocumentType, ProjectDocumentUpload } from "@/types";

import { LABEL_CLASS } from "./styles";

interface Slot {
  docType: ProjectDocumentType;
  label: string;
  hint: string;
  accept: string;
  icon: typeof FileText;
  /** Acepta PDF además de Excel: el PDF lo transcribe el asistente. */
  readsPdfWithModel?: boolean;
}

export const PDF_MODEL_NOTICE = "Se leerá con el asistente; revisa los datos antes de aplicar.";

function isPdf(file: File | undefined): boolean {
  return !!file && (file.type === "application/pdf" || file.name.toLowerCase().endsWith(".pdf"));
}

export const UPLOAD_SLOTS: Slot[] = [
  {
    docType: "ficha",
    label: "Ficha del proyecto",
    hint: "PDF con mandante, constructora, modalidad, retención, montos y fechas. La lee el asistente de la organización.",
    accept: "application/pdf,.pdf",
    icon: FileText,
  },
  {
    docType: "presupuesto",
    label: "Presupuesto",
    hint: "Excel con las columnas Ítem, Descripción, Unidad, Cantidad, P.U. y Total, o el mismo presupuesto en PDF.",
    accept: ".xlsx,.pdf,application/pdf",
    icon: FileSpreadsheet,
    readsPdfWithModel: true,
  },
  {
    docType: "gantt",
    label: "Carta Gantt",
    hint: "Excel con la hoja Programa: EDT, Actividad, Duración, Inicio, Fin y % al corte, o la misma Gantt en PDF.",
    accept: ".xlsx,.pdf,application/pdf",
    icon: FileSpreadsheet,
    readsPdfWithModel: true,
  },
  {
    docType: "plano",
    label: "Plano",
    hint: "Planta en DXF (trae los recintos exactos), PDF o imagen. Al guardar, Probee ubica cada partida en su recinto y propone criterios de calidad.",
    accept: ".dxf,.pdf,.png,.jpg,.jpeg,application/pdf,image/png,image/jpeg",
    icon: MapIcon,
  },
];

interface UploadStepProps {
  isBusy: boolean;
  /** Con archivos los sube y luego lee la propuesta; sin archivos usa los que ya estaban cargados. */
  onContinue: (uploads: ProjectDocumentUpload[]) => void;
}

export function UploadStep({ isBusy, onContinue }: UploadStepProps) {
  const [files, setFiles] = useState<Partial<Record<ProjectDocumentType, File>>>({});
  const uploads: ProjectDocumentUpload[] = UPLOAD_SLOTS.flatMap(({ docType }) => {
    const file = files[docType];
    return file ? [{ file, docType }] : [];
  });

  return (
    <Card className="flex flex-col gap-5 p-5">
      <div className="flex flex-col gap-1">
        <h2 className="text-lg font-semibold text-content-strong">1. Sube los documentos</h2>
        <p className="text-sm text-content-muted">
          El presupuesto y la Gantt en Excel se leen sin modelo; si vienen en PDF, los transcribe el asistente y Probee hace
          las mismas verificaciones. El plano es opcional: sin él las partidas quedan sin recinto y las ubicas después en la vista del plano. Si ya los subiste antes, puedes continuar sin elegir archivos: se usa el último de cada tipo.
        </p>
      </div>

      <ul className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
        {UPLOAD_SLOTS.map(({ docType, label, hint, accept, icon: Icon, readsPdfWithModel }) => (
          <li key={docType} className="flex flex-col gap-2 rounded-xl border border-line/10 bg-canvas p-4">
            <label htmlFor={`upload-${docType}`} className={`${LABEL_CLASS} flex items-center gap-2`}>
              <Icon className="h-5 w-5 text-brand-600" aria-hidden />
              {label}
            </label>
            <p className="text-sm text-content-muted">{hint}</p>
            <input
              id={`upload-${docType}`}
              type="file"
              accept={accept}
              disabled={isBusy}
              onChange={(event) => {
                const file = event.target.files?.[0];
                setFiles((current) => ({ ...current, [docType]: file }));
              }}
              className="text-sm"
            />
            {readsPdfWithModel && isPdf(files[docType]) && (
              <p role="note" className="flex gap-2 rounded-lg bg-amber-50 px-3 py-2 text-sm text-amber-900">
                <Sparkles className="mt-0.5 h-4 w-4 shrink-0" aria-hidden />
                {PDF_MODEL_NOTICE}
              </p>
            )}
          </li>
        ))}
      </ul>

      <div className="flex justify-end">
        <Button disabled={isBusy} onClick={() => onContinue(uploads)}>
          {isBusy ? <Loader2 className="h-5 w-5 animate-spin" aria-hidden /> : <Upload className="h-5 w-5" aria-hidden />}
          {isBusy ? "Leyendo documentos…" : uploads.length > 0 ? "Subir y leer documentos" : "Continuar con los ya cargados"}
        </Button>
      </div>
    </Card>
  );
}
