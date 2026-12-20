"use client";

import { CheckCircle2, FileSpreadsheet, FileText, Loader2, Sparkles, Upload, X } from "lucide-react";
import { useState, type DragEvent } from "react";

import { cn } from "@/shared/lib/utils";
import { Button } from "@/shared/ui";
import type { ProjectDocumentType, ProjectDocumentUpload } from "@/types";

import { StepCard } from "./StepCard";

interface Slot {
  docType: ProjectDocumentType;
  label: string;
  hint: string;
  formats: string;
  accept: string;
  icon: typeof FileText;
  readsPdfWithModel?: boolean;
}

export const PDF_MODEL_NOTICE = "Se leerá con el asistente; revisa los datos antes de aplicar.";

function isPdf(file: File | undefined): boolean {
  return !!file && (file.type === "application/pdf" || file.name.toLowerCase().endsWith(".pdf"));
}

const sizeFormatter = new Intl.NumberFormat("es-CL", { maximumFractionDigits: 1 });

function formatSize(bytes: number): string {
  return bytes < 1024 * 1024 ? `${sizeFormatter.format(bytes / 1024)} KB` : `${sizeFormatter.format(bytes / 1024 / 1024)} MB`;
}

export const UPLOAD_SLOTS: Slot[] = [
  {
    docType: "ficha",
    label: "Ficha del proyecto",
    hint: "Mandante, constructora, modalidad, retención, montos y fechas. La lee el asistente de la organización.",
    formats: "PDF",
    accept: "application/pdf,.pdf",
    icon: FileText,
  },
  {
    docType: "presupuesto",
    label: "Presupuesto",
    hint: "Columnas Ítem, Descripción, Unidad, Cantidad, P.U. y Total.",
    formats: "Excel o PDF",
    accept: ".xlsx,.pdf,application/pdf",
    icon: FileSpreadsheet,
    readsPdfWithModel: true,
  },
  {
    docType: "gantt",
    label: "Carta Gantt",
    hint: "Hoja Programa con EDT, Actividad, Duración, Inicio, Fin y % al corte.",
    formats: "Excel o PDF",
    accept: ".xlsx,.pdf,application/pdf",
    icon: FileSpreadsheet,
    readsPdfWithModel: true,
  },
];

interface UploadStepProps {
  isBusy: boolean;
  onContinue: (uploads: ProjectDocumentUpload[]) => void;
}

export function UploadStep({ isBusy, onContinue }: UploadStepProps) {
  const [files, setFiles] = useState<Partial<Record<ProjectDocumentType, File>>>({});
  const [draggingType, setDraggingType] = useState<ProjectDocumentType | null>(null);
  const uploads: ProjectDocumentUpload[] = UPLOAD_SLOTS.flatMap(({ docType }) => {
    const file = files[docType];

    return file ? [{ file, docType }] : [];
  });

  function setFile(docType: ProjectDocumentType, file: File | undefined) {
    setFiles((current) => ({ ...current, [docType]: file }));
  }

  function handleDrop(event: DragEvent<HTMLLIElement>, docType: ProjectDocumentType) {
    event.preventDefault();
    setDraggingType(null);

    if (!isBusy)
      setFile(docType, event.dataTransfer.files[0]);
  }

  return (
    <StepCard
      title="1. Sube los documentos"
      description="El presupuesto y la Gantt en Excel se leen sin modelo; si vienen en PDF, los transcribe el asistente y Probee hace las mismas verificaciones. Si ya los subiste antes, puedes continuar sin elegir archivos: se usa el último de cada tipo."
    >
      <ul className="grid min-w-0 grid-cols-1 gap-3 md:grid-cols-3 md:gap-4">
        {UPLOAD_SLOTS.map(({ docType, label, hint, formats, accept, icon: Icon, readsPdfWithModel }) => {
          const file = files[docType];

          return (
            <li
              key={docType}
              onDragOver={(event) => {
                event.preventDefault();
                setDraggingType(docType);
              }}
              onDragLeave={() => setDraggingType(null)}
              onDrop={(event) => handleDrop(event, docType)}
              className={cn(
                "relative flex min-w-0 flex-col gap-3 rounded-xl border border-dashed p-4 transition-colors duration-150",
                draggingType === docType ? "border-brand-500 bg-brand-50/60" : file ? "border-emerald-500/40 bg-emerald-50/40" : "border-line/20 bg-canvas/60",
              )}
            >
              <div className="flex items-start gap-3">
                <span
                  className={cn(
                    "flex h-10 w-10 shrink-0 items-center justify-center rounded-lg ring-1 ring-inset",
                    file ? "bg-emerald-50 text-emerald-700 ring-emerald-600/20" : "bg-surface text-brand-600 ring-line/15",
                  )}
                >
                  {file ? <CheckCircle2 className="h-5 w-5" aria-hidden /> : <Icon className="h-5 w-5" aria-hidden />}
                </span>
                <div className="flex min-w-0 flex-col gap-0.5">
                  <label htmlFor={`upload-${docType}`} className="text-base font-semibold text-content-strong md:text-sm">
                    {label}
                  </label>
                  <span className="text-sm text-content-faint">{formats}</span>
                </div>
              </div>
              <p className="text-sm text-content-muted">{hint}</p>
              <input
                id={`upload-${docType}`}
                type="file"
                accept={accept}
                disabled={isBusy}
                onChange={(event) => setFile(docType, event.target.files?.[0])}
                className="peer sr-only"
              />
              {file
                ? (
                    <div className="mt-auto flex min-w-0 items-center gap-2 rounded-lg border border-line/[0.1] bg-surface px-3 py-2">
                      <span className="min-w-0 flex-1">
                        <span className="block truncate text-sm font-medium text-content-strong" title={file.name}>{file.name}</span>
                        <span className="tabular block text-sm text-content-faint">{formatSize(file.size)}</span>
                      </span>
                      <button
                        type="button"
                        aria-label={`Quitar ${label}`}
                        disabled={isBusy}
                        onClick={() => setFile(docType, undefined)}
                        className="flex h-11 w-11 shrink-0 items-center justify-center rounded-md text-content-muted outline-none hover:bg-hover/[0.06] hover:text-content-strong focus-visible:outline-2 focus-visible:outline-accent md:h-8 md:w-8"
                      >
                        <X className="h-4 w-4" aria-hidden />
                      </button>
                    </div>
                  )
                : (
                    <label
                      htmlFor={`upload-${docType}`}
                      aria-hidden
                      className="mt-auto flex min-h-11 cursor-pointer items-center justify-center gap-2 rounded-lg border border-line/15 bg-surface px-3 text-sm font-medium text-content-strong shadow-[0_1px_2px_rgb(15_23_42/0.04)] transition-colors hover:border-line/25 peer-focus-visible:ring-[3px] peer-focus-visible:ring-accent/20 peer-disabled:cursor-not-allowed peer-disabled:opacity-60"
                    >
                      <Upload className="h-4 w-4 text-content-muted" aria-hidden />
                      <span className="hidden md:inline">Arrastra o elige un archivo</span>
                      <span className="md:hidden">Elegir archivo</span>
                    </label>
                  )}
              {readsPdfWithModel && isPdf(file) && (
                <p role="note" className="flex gap-2 rounded-lg bg-amber-50 px-3 py-2 text-sm text-amber-900 ring-1 ring-inset ring-amber-600/15">
                  <Sparkles className="mt-0.5 h-4 w-4 shrink-0" aria-hidden />
                  {PDF_MODEL_NOTICE}
                </p>
              )}
            </li>
          );
        })}
      </ul>
      <div className="flex flex-col-reverse gap-3 border-t border-line/[0.07] pt-4 sm:flex-row sm:items-center sm:justify-between">
        <p className="text-sm text-content-muted">
          {uploads.length === 0 ? "Sin archivos nuevos: se usarán los ya cargados." : `${uploads.length} de ${UPLOAD_SLOTS.length} documentos listos.`}
        </p>
        <Button disabled={isBusy} onClick={() => onContinue(uploads)} className="w-full sm:w-auto">
          {isBusy ? <Loader2 className="h-5 w-5 animate-spin" aria-hidden /> : <Upload className="h-5 w-5" aria-hidden />}
          {isBusy ? "Leyendo documentos…" : uploads.length > 0 ? "Subir y leer documentos" : "Continuar con los ya cargados"}
        </Button>
      </div>
    </StepCard>
  );
}
