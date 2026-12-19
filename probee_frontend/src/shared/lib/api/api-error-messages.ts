export const CONNECTION_ERROR_MESSAGE =
  "No se pudo conectar con el servidor. Revisa tu conexión e intenta de nuevo.";

export const UNEXPECTED_ERROR_MESSAGE =
  "Ocurrió un error inesperado. Intenta de nuevo.";

const STATUS_MESSAGES: Record<number, string> = {
  403: "No tienes permiso para realizar esta acción.",
  404: "No se encontró lo que buscas. Puede haber sido eliminado.",
  413: "El archivo o los datos enviados son demasiado grandes.",
  429: "Hiciste demasiadas solicitudes seguidas. Espera unos segundos e intenta de nuevo.",
  500: "El servidor tuvo un error interno. Intenta de nuevo; si persiste, avisa al administrador.",
  502: "El servidor no está respondiendo (puerta de enlace). Intenta de nuevo en unos minutos.",
  503: "El servicio no está disponible por ahora. Intenta de nuevo en unos minutos.",
  504: "El servidor tardó demasiado en responder. Intenta de nuevo.",
};

export function messageForStatus(statusCode: number): string {
  return STATUS_MESSAGES[statusCode] ?? UNEXPECTED_ERROR_MESSAGE;
}
