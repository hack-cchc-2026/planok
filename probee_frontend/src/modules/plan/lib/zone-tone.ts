export type ZoneTone = "red" | "amber" | "green" | "gray";

export const ZONE_TONE_LABELS: Record<ZoneTone, string> = {
  red: "Con atraso",
  amber: "En revisión u observada",
  green: "Con avance",
  gray: "Sin avance",
};

export const ZONE_TONE_COLORS: Record<ZoneTone, string> = {
  red: "#dc2626",
  amber: "#d97706",
  green: "#16a34a",
  gray: "#64748b",
};
