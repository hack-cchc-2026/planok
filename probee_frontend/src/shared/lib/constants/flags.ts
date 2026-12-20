import type { Flag } from "@/types";

export const FLAG_LABELS: Record<Flag, string> = {
  foto_repetida: "Foto repetida",
  fuera_de_zona: "Fuera de zona",
  foto_antigua: "Foto antigua",
  sin_ubicacion: "Sin ubicación",
  sin_geocerca: "Obra sin ubicar",
};

export const FLAG_DESCRIPTIONS: Record<Flag, string> = {
  foto_repetida: "La misma foto ya se usó en otra evidencia.",
  fuera_de_zona: "Se tomó lejos de la obra.",
  foto_antigua: "Se tomó más de 24 horas antes de registrarla.",
  sin_ubicacion: "La foto no trae ubicación.",
  sin_geocerca: "La obra aún no está ubicada: no se puede comprobar si la foto se tomó en ella.",
};
