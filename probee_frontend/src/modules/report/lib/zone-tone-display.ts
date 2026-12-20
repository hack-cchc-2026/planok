import type { ZoneTone } from "@/types";

export const ZONE_TONE_COLORS: Record<ZoneTone, string> = {
  rojo: "#f87171",
  amarillo: "#fbbf24",
  verde: "#4ade80",
  gris: "#94a3b8",
};

export const ZONE_TONE_LABELS: Record<ZoneTone, string> = {
  rojo: "Con atraso",
  amarillo: "En revisión u observada",
  verde: "Con avance",
  gris: "Sin avance",
};
