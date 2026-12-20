"use client";

import { CheckCircle2, FileText, Sparkles, Upload, X } from "lucide-react";
import { useState, type DragEvent } from "react";

import { cn } from "@/shared/lib/utils";
import type { ProjectDocumentType } from "@/types";

export interface Slot {
  docType: ProjectDocumentType;
  label: string;
  hint: string;
  formats: string;
  accept: string;
  icon: typeof FileText;
  readsPdfWithModel?: boolean;
  multiple?: boolean;
}

export const PDF_MODEL_NOTICE = "Se leerá con el asistente; revisa los datos antes de aplicar.";

const sizeFormatter = new Intl.NumberFormat("es-CL", { maximumFractionDigits: 1 });

function formatSize(bytes: number): string {
  return bytes < 1024 * 1024 ? `${sizeFormatter.format(bytes / 1024)} KB` : `${sizeFormatter.format(bytes / 1024 / 1024)} MB`;
}

function isPdf(file: File): boolean {
  return file.type === "application/pdf" || file.name.toLowerCase().endsWith(".pdf");
}

interface UploadSlotCardProps {
  slot: Slot;
  files: File[];
  isBusy: boolean;
  onChange: (files: File[]) => void;
}

export function UploadSlotCard({ slot, files, isBusy, onChange }: UploadSlotCardProps) {
  const { docType, label, hint, formats, accept, icon: Icon, readsPdfWithModel, multiple } = slot;
  const [isDragging, setIsDragging] = useState(false);
  const hasFiles = files.length > 0;
  const inputId = `upload-${docType}`;

  function choose(chosen: File[]) {
    onChange(multiple ? chosen : chosen.slice(0, 1));
  }

  function handleDrop(event: DragEvent<HTMLLIElement>) {
    event.preventDefault();
    setIsDragging(false);

    if (!isBusy)
      choose(Array.from(event.dataTransfer.files));
  }

  return (
    <li
      onDragOver={(event) => {
        event.preventDefault();
        setIsDragging(true);
      }}
      onDragLeave={() => setIsDragging(false)}
      onDrop={handleDrop}
      className={cn(
        "relative flex min-w-0 flex-col gap-3 rounded-xl border border-dashed p-4 transition-colors duration-150",
        isDragging ? "border-brand-500 bg-brand-50/60" : hasFiles ? "border-emerald-500/40 bg-emerald-50/40" : "border-line/20 bg-canvas/60",
      )}
    >
      <div className="flex items-start gap-3">
        <span
          className={cn(
            "flex h-10 w-10 shrink-0 items-center justify-center rounded-lg ring-1 ring-inset",
            hasFiles ? "bg-emerald-50 text-emerald-700 ring-emerald-600/20" : "bg-surface text-brand-600 ring-line/15",
          )}
        >
          {hasFiles ? <CheckCircle2 className="h-5 w-5" aria-hidden /> : <Icon className="h-5 w-5" aria-hidden />}
        </span>
        <div className="flex min-w-0 flex-col gap-0.5">
          <label htmlFor={inputId} className="text-base font-semibold text-content-strong md:text-sm">
            {label}
          </label>
          <span className="text-sm text-content-faint">{formats}</span>
        </div>
      </div>
      <p className="text-sm text-content-muted">{hint}</p>
      <input
        id={inputId}
        type="file"
        accept={accept}
        multiple={multiple}
        disabled={isBusy}
        onChange={(event) => choose(Array.from(event.target.files ?? []))}
        className="peer sr-only"
      />
      {hasFiles && (
        <ul className="mt-auto flex min-w-0 flex-col gap-2">
          {files.map((file, index) => (
            <li key={`${file.name}-${index}`} className="flex min-w-0 items-center gap-2 rounded-lg border border-line/[0.1] bg-surface px-3 py-2">
              <span className="min-w-0 flex-1">
                <span className="block truncate text-sm font-medium text-content-strong" title={file.name}>{file.name}</span>
                <span className="tabular block text-sm text-content-faint">{formatSize(file.size)}</span>
              </span>
              <button
                type="button"
                aria-label={files.length > 1 ? `Quitar ${file.name}` : `Quitar ${label}`}
                disabled={isBusy}
                onClick={() => onChange(files.filter((_, current) => current !== index))}
                className="flex h-11 w-11 shrink-0 items-center justify-center rounded-md text-content-muted outline-none hover:bg-hover/[0.06] hover:text-content-strong focus-visible:outline-2 focus-visible:outline-accent md:h-8 md:w-8"
              >
                <X className="h-4 w-4" aria-hidden />
              </button>
            </li>
          ))}
        </ul>
      )}
      {(!hasFiles || multiple) && (
        <label
          htmlFor={inputId}
          aria-hidden
          className={cn(
            "flex min-h-11 cursor-pointer items-center justify-center gap-2 rounded-lg border border-line/15 bg-surface px-3 text-sm font-medium text-content-strong shadow-[0_1px_2px_rgb(15_23_42/0.04)] transition-colors hover:border-line/25 peer-focus-visible:ring-[3px] peer-focus-visible:ring-accent/20 peer-disabled:cursor-not-allowed peer-disabled:opacity-60",
            !hasFiles && "mt-auto",
          )}
        >
          <Upload className="h-4 w-4 text-content-muted" aria-hidden />
          <span className="hidden md:inline">{hasFiles ? "Cambiar archivos" : multiple ? "Arrastra o elige archivos" : "Arrastra o elige un archivo"}</span>
          <span className="md:hidden">{hasFiles ? "Cambiar archivos" : multiple ? "Elegir archivos" : "Elegir archivo"}</span>
        </label>
      )}
      {readsPdfWithModel && files.some(isPdf) && (
        <p role="note" className="flex gap-2 rounded-lg bg-amber-50 px-3 py-2 text-sm text-amber-900 ring-1 ring-inset ring-amber-600/15">
          <Sparkles className="mt-0.5 h-4 w-4 shrink-0" aria-hidden />
          {PDF_MODEL_NOTICE}
        </p>
      )}
    </li>
  );
}
