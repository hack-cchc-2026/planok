export type ZoneTone = "red" | "amber" | "green" | "gray";

export const ZONE_TONE_LABELS: Record<ZoneTone, string> = {
  red: "Con atraso",
  amber: "En revisión u observada",
  green: "Con avance",
  gray: "Sin avance",
};

export const ZONE_TONE_FILLS: Record<ZoneTone, { fill: string; stroke: string }> = {
  red: { fill: "#fecaca", stroke: "#b91c1c" },
  amber: { fill: "#fde68a", stroke: "#b45309" },
  green: { fill: "#bbf7d0", stroke: "#15803d" },
  gray: { fill: "#e5e7eb", stroke: "#4b5563" },
};
