import type { ZoneTone } from "@/types";

export const ZONE_TONE_COLORS: Record<ZoneTone, string> = {
  rojo: "#dc2626",
  amarillo: "#d97706",
  verde: "#16a34a",
  gris: "#64748b",
};

export const ZONE_TONE_LABELS: Record<ZoneTone, string> = {
  rojo: "Con atraso",
  amarillo: "En revisión u observada",
  verde: "Con avance",
  gris: "Sin avance",
};
