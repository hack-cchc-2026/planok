import type { LayerDiscipline } from "@/types";

/** Mismos colores con que el servidor dibuja las capas DXF. */
export const LAYER_DISCIPLINE_COLORS: Record<LayerDiscipline, string> = {
  electrica: "#d97706",
  sanitaria: "#2563eb",
  estructura: "#be185d",
  otra: "#16a34a",
};

export const LAYER_DISCIPLINE_LABELS: Record<LayerDiscipline, string> = {
  electrica: "Eléctrica",
  sanitaria: "Sanitaria",
  estructura: "Estructura",
  otra: "Otra especialidad",
};

export const SHEET_FILE_ACCEPT = ".pdf,.dxf,.png,.jpg,.jpeg,.webp,application/pdf,image/png,image/jpeg,image/webp";

export const INPUT_CLASS
  = "h-11 w-full rounded-xl border border-line/15 bg-surface px-3 text-base text-content-strong outline-none focus-visible:border-accent focus-visible:ring-2 focus-visible:ring-accent/30 disabled:opacity-60 md:text-sm";
export const LABEL_CLASS = "text-sm font-semibold text-content-strong";
