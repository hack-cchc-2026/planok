"use client";

import { Info, Loader2 } from "lucide-react";
import { useEffect, useId, useState, type FormEvent } from "react";

import { useDataSource } from "@/shared/lib/data-source";
import { Button, Modal } from "@/shared/ui";
import type { LayerDiscipline, PlanSheet } from "@/types";

import { describeLevels, formatLevelsInput, parseLevels } from "../../lib/sheets";
import { INPUT_CLASS, LABEL_CLASS, LAYER_DISCIPLINE_LABELS, SHEET_FILE_ACCEPT } from "./layer-colors";

/** Qué se hace en el formulario: subir una lámina, subir una capa a una lámina o cambiar nombre y pisos. */
export type SheetFormMode =
  | { kind: "sheet" }
  | { kind: "layer"; sheet: PlanSheet }
  | { kind: "edit"; sheet: PlanSheet };

interface SheetFormModalProps {
  mode: SheetFormMode | null;
  onClose: () => void;
  /** Recibe la lámina creada o editada; al subir una capa, la lámina a la que se agregó. */
  onSaved: (sheetId: string, created: PlanSheet | null) => void;
}

const TITLES = { sheet: "Agregar lámina", layer: "Agregar capa de especialidad", edit: "Editar lámina" } as const;
const DISCIPLINES = Object.keys(LAYER_DISCIPLINE_LABELS) as LayerDiscipline[];

const CODE_PREFIX = /^([A-Za-z]{2,4}-\d{1,3})[\s_-]+(.+)$/;

/** "ARQ-01_Planta_Tipo.dxf" da el código "ARQ-01" y el nombre "Planta Tipo". */
export function splitFileName(fileName: string): { code: string | null; name: string } {
  const base = fileName.replace(/\.[^.]+$/, "").replace(/_+/g, " ").trim();
  const match = CODE_PREFIX.exec(base);

  return match ? { code: match[1]!.toUpperCase(), name: match[2]!.trim() } : { code: null, name: base };
}

function isPdf(file: File | null): boolean {
  return Boolean(file && (file.type === "application/pdf" || file.name.toLowerCase().endsWith(".pdf")));
}

export function SheetFormModal({ mode, onClose, onSaved }: SheetFormModalProps) {
  const dataSource = useDataSource();
  const formId = useId();
  const [file, setFile] = useState<File | null>(null);
  const [name, setName] = useState("");
  const [code, setCode] = useState("");
  const [levelsText, setLevelsText] = useState("");
  const [page, setPage] = useState("1");
  const [discipline, setDiscipline] = useState<LayerDiscipline>("electrica");
  const [error, setError] = useState<string | null>(null);
  const [isSaving, setIsSaving] = useState(false);

  useEffect(() => {
    setFile(null);
    setPage("1");
    setError(null);
    setDiscipline("electrica");
    setName(mode?.kind === "edit" ? mode.sheet.name : "");
    setCode(mode?.kind === "edit" ? mode.sheet.code ?? "" : "");
    setLevelsText(mode?.kind === "edit" ? formatLevelsInput(mode.sheet.levels) : "");
  }, [mode]);

  if (!mode)
    return null;

  const parsedLevels = parseLevels(levelsText);
  const needsFile = mode.kind !== "edit";
  const askLevels = mode.kind !== "layer";

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();

    if (!mode || isSaving)
      return;

    if (needsFile && !file) {
      setError("Elige el archivo de la lámina.");
      return;
    }

    if (!name.trim()) {
      setError("Escribe un nombre.");
      return;
    }

    if (askLevels && parsedLevels.error) {
      setError(parsedLevels.error);
      return;
    }

    const levels = parsedLevels.levels ?? [];
    const pdfPage = isPdf(file) ? Math.max(1, Number(page) || 1) : null;

    setIsSaving(true);
    setError(null);

    try {
      if (mode.kind === "sheet" && file) {
        const sheet = await dataSource.createSheet({ file, name: name.trim(), code: code.trim(), levels, page: pdfPage });
        onSaved(sheet.id, sheet);
      } else if (mode.kind === "layer" && file) {
        await dataSource.addSheetLayer({ sheetId: mode.sheet.id, file, name: name.trim(), discipline, page: pdfPage });
        onSaved(mode.sheet.id, null);
      } else if (mode.kind === "edit") {
        const sheet = await dataSource.updateSheet(mode.sheet.id, { name: name.trim(), code: code.trim() || null, levels });
        onSaved(sheet.id, null);
      }
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "No se pudo guardar.");
    } finally {
      setIsSaving(false);
    }
  }

  return (
    <Modal
      isOpen
      title={TITLES[mode.kind]}
      description={mode.kind === "layer" ? `Sobre la lámina ${mode.sheet.name}` : undefined}
      onClose={isSaving ? () => {} : onClose}
      footer={(
        <div className="flex items-center justify-end gap-3">
          <Button variant="secondary" onClick={onClose} disabled={isSaving}>Cancelar</Button>
          <Button type="submit" form={formId} disabled={isSaving}>
            {isSaving && <Loader2 className="h-4 w-4 animate-spin" aria-hidden />}
            {isSaving ? "Guardando…" : mode.kind === "edit" ? "Guardar" : "Subir"}
          </Button>
        </div>
      )}
    >
      <form id={formId} onSubmit={handleSubmit} className="flex flex-col gap-4" noValidate>
        {needsFile && (
          <div className="flex gap-3 rounded-xl bg-brand-50 p-3 text-sm text-content">
            <Info className="mt-0.5 h-4 w-4 shrink-0 text-brand-700" aria-hidden />
            {mode.kind === "sheet"
              ? (
                  <ul className="flex list-disc flex-col gap-1 pl-4">
                    <li>Una planta por página o archivo. Mejor un DXF: trae medidas exactas y se proponen los recintos solos.</li>
                    <li>Si es una planta tipo, indica todos los pisos que cubre (por ejemplo 2-14).</li>
                    <li>Si tienes DWG, expórtalo a DXF; si no se puede, a PDF.</li>
                  </ul>
                )
              : (
                  <p>
                    La capa debe tener el mismo encuadre que la planta de arquitectura para calzar encima. Con DXF se
                    usa el encuadre de la lámina y se omiten los muros y el rótulo que ya están en ella.
                  </p>
                )}
          </div>
        )}

        {needsFile && (
          <div className="flex flex-col gap-1.5">
            <label htmlFor={`${formId}-file`} className={LABEL_CLASS}>Archivo (DXF, PDF o imagen)</label>
            <input
              id={`${formId}-file`}
              type="file"
              accept={SHEET_FILE_ACCEPT}
              disabled={isSaving}
              onChange={(event) => {
                const chosen = event.target.files?.[0] ?? null;
                setFile(chosen);
                if (chosen) {
                  const suggested = splitFileName(chosen.name);
                  if (!name.trim())
                    setName(suggested.name);
                  if (suggested.code && !code.trim())
                    setCode(suggested.code);
                }
              }}
              className="text-sm text-content file:mr-3 file:rounded-lg file:border-0 file:bg-brand-50 file:px-3 file:py-2 file:font-semibold file:text-brand-700"
            />
          </div>
        )}

        {isPdf(file) && (
          <div className="flex flex-col gap-1.5">
            <label htmlFor={`${formId}-page`} className={LABEL_CLASS}>Página del PDF</label>
            <input
              id={`${formId}-page`}
              type="number"
              min={1}
              value={page}
              disabled={isSaving}
              onChange={(event) => setPage(event.target.value)}
              className={`${INPUT_CLASS} max-w-32`}
            />
          </div>
        )}

        <div className="grid gap-4 sm:grid-cols-[1fr_10rem]">
          <div className="flex flex-col gap-1.5">
            <label htmlFor={`${formId}-name`} className={LABEL_CLASS}>Nombre</label>
            <input
              id={`${formId}-name`}
              value={name}
              maxLength={100}
              disabled={isSaving}
              placeholder={mode.kind === "layer" ? "Eléctrica planta tipo" : "Planta tipo"}
              onChange={(event) => setName(event.target.value)}
              className={INPUT_CLASS}
            />
          </div>

          {mode.kind === "layer"
            ? (
                <div className="flex flex-col gap-1.5">
                  <label htmlFor={`${formId}-discipline`} className={LABEL_CLASS}>Especialidad</label>
                  <select
                    id={`${formId}-discipline`}
                    value={discipline}
                    disabled={isSaving}
                    onChange={(event) => setDiscipline(event.target.value as LayerDiscipline)}
                    className={INPUT_CLASS}
                  >
                    {DISCIPLINES.map((option) => (
                      <option key={option} value={option}>{LAYER_DISCIPLINE_LABELS[option]}</option>
                    ))}
                  </select>
                </div>
              )
            : (
                <div className="flex flex-col gap-1.5">
                  <label htmlFor={`${formId}-code`} className={LABEL_CLASS}>Código</label>
                  <input
                    id={`${formId}-code`}
                    value={code}
                    maxLength={30}
                    disabled={isSaving}
                    placeholder="ARQ-01"
                    onChange={(event) => setCode(event.target.value)}
                    className={INPUT_CLASS}
                  />
                </div>
              )}
        </div>

        {askLevels && (
          <div className="flex flex-col gap-1.5">
            <label htmlFor={`${formId}-levels`} className={LABEL_CLASS}>Pisos que cubre</label>
            <input
              id={`${formId}-levels`}
              value={levelsText}
              disabled={isSaving}
              placeholder="2-14 o -2, -1"
              aria-describedby={`${formId}-levels-hint`}
              onChange={(event) => setLevelsText(event.target.value)}
              className={INPUT_CLASS}
            />
            <p id={`${formId}-levels-hint`} className="text-sm text-content-muted">
              {parsedLevels.error ?? (parsedLevels.levels.length
                ? describeLevels(parsedLevels.levels)
                : "Rango con guion y subterráneos con signo menos. Puedes dejarlo vacío y completarlo después.")}
            </p>
          </div>
        )}

        {error && <p role="alert" className="text-sm font-semibold text-red-700">{error}</p>}
      </form>
    </Modal>
  );
}
