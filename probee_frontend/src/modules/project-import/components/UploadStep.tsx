"use client";

import { FileSpreadsheet, FileText, Layers, Loader2, Map as MapIcon, Upload } from "lucide-react";
import { useState } from "react";

import { Button } from "@/shared/ui";
import type { ProjectDocumentType, ProjectDocumentUpload } from "@/types";
import { StepCard } from "./StepCard";
import { UploadSlotCard, type Slot } from "./UploadSlotCard";

const DRAWING_ACCEPT = ".dxf,.pdf,.png,.jpg,.jpeg,application/pdf,image/png,image/jpeg";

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
  {
    docType: "plano",
    label: "Plano",
    hint: "El DXF trae los recintos exactos. Al guardar, Probee ubica cada partida en su recinto y propone criterios de calidad.",
    formats: "DXF, PDF o imagen · opcional",
    accept: DRAWING_ACCEPT,
    icon: MapIcon,
  },
  {
    docType: "especialidad",
    label: "Especialidades",
    hint: "Un archivo por especialidad (eléctrica, sanitaria, estructura) con el mismo encuadre del plano. Se agregan como capas de la lámina y habilitan «Proponer criterios».",
    formats: "DXF, PDF o imagen · varios · opcional",
    accept: DRAWING_ACCEPT,
    icon: Layers,
    multiple: true,
  },
];

interface UploadStepProps {
  isBusy: boolean;
  onContinue: (uploads: ProjectDocumentUpload[]) => void;
}

export function UploadStep({ isBusy, onContinue }: UploadStepProps) {
  const [files, setFiles] = useState<Partial<Record<ProjectDocumentType, File[]>>>({});

  const uploads: ProjectDocumentUpload[] = UPLOAD_SLOTS.flatMap(({ docType }) => {
    return (files[docType] ?? []).map((file) => ({ file, docType }));
  });
  const readySlots = UPLOAD_SLOTS.filter(({ docType }) => (files[docType] ?? []).length > 0).length;

  return (
    <StepCard
      title="1. Sube los documentos"
      description="El presupuesto y la Gantt en Excel se leen sin modelo; si vienen en PDF, los transcribe el asistente y Probee hace las mismas verificaciones. El plano y las especialidades son opcionales: sin plano las partidas quedan sin recinto y las ubicas después en la vista del plano. Si ya los subiste antes, puedes continuar sin elegir archivos: se usa el último de cada tipo."
    >
      <ul className="grid min-w-0 grid-cols-1 gap-3 md:grid-cols-2 md:gap-4 xl:grid-cols-3">
        {UPLOAD_SLOTS.map((slot) => (
          <UploadSlotCard
            key={slot.docType}
            slot={slot}
            files={files[slot.docType] ?? []}
            isBusy={isBusy}
            onChange={(chosen) => setFiles((current) => ({ ...current, [slot.docType]: chosen }))}
          />
        ))}
      </ul>
      <div className="flex flex-col-reverse gap-3 border-t border-line/[0.07] pt-4 sm:flex-row sm:items-center sm:justify-between">
        <p className="text-sm text-content-muted">
          {uploads.length === 0 ? "Sin archivos nuevos: se usarán los ya cargados." : `${readySlots} de ${UPLOAD_SLOTS.length} documentos listos.`}
        </p>
        <Button disabled={isBusy} onClick={() => onContinue(uploads)} className="w-full sm:w-auto">
          {isBusy ? <Loader2 className="h-5 w-5 animate-spin" aria-hidden /> : <Upload className="h-5 w-5" aria-hidden />}
          {isBusy ? "Leyendo documentos…" : uploads.length > 0 ? "Subir y leer documentos" : "Continuar con los ya cargados"}
        </Button>
      </div>
    </StepCard>
  );
}
