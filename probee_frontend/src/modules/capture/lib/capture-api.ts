import type { Result } from "@/types";

export const CAPTURE_TOKEN_STORAGE_KEY = "probee.capture-token";
const CAPTURE_API_PATH = "/api/capture";

export interface CaptureDetails {
  status: "pending" | "processing" | "completed" | "expired";
  organization: string;
  project: { id: string; name: string };
  userName: string;
  workItem: { id: string; name: string; criteria?: string[]; criteriaSources?: Record<string, string> };
  result: Result;
  criteriaMet: string[];
  comment: string;
  expiresAt: string;
  evidenceId: string | null;
  maxVideos: number;
  /** Videos o audios que ya se enviaron por el chat y se incluirán en la evidencia. */
  preloadedMedia: number;
}

export interface CaptureSubmitResult {
  evidenceId: string;
  workItemId: string;
  flags: string[];
  hasLocation: boolean;
}

export interface CapturedMediaMeta {
  hash: string;
  lat: number | null;
  lon: number | null;
  capturedAt: string;
}

export class CaptureError extends Error {}

/** El token llega en el fragmento (#t=...): no viaja al servidor en la URL. Se guarda en la pestaña por si recarga. */
export function readCaptureToken(): string | null {
  if (typeof window === "undefined")
    return null;
  const fromHash = new URLSearchParams(window.location.hash.slice(1)).get("t");
  if (fromHash) {
    window.sessionStorage.setItem(CAPTURE_TOKEN_STORAGE_KEY, fromHash);
    window.history.replaceState(null, "", window.location.pathname);
    return fromHash;
  }
  return window.sessionStorage.getItem(CAPTURE_TOKEN_STORAGE_KEY);
}

async function parseError(response: Response): Promise<CaptureError> {
  const body = (await response.json().catch(() => ({}))) as { error?: string };
  return new CaptureError(body.error ?? "No se pudo completar la acción. Intenta de nuevo.");
}

export async function fetchCapture(token: string): Promise<CaptureDetails> {
  let response: Response;
  try {
    response = await fetch(CAPTURE_API_PATH, { headers: { authorization: `Capture ${token}` }, cache: "no-store" });
  } catch {
    throw new CaptureError("No hay conexión. Revisa la señal e intenta de nuevo.");
  }
  if (!response.ok)
    throw await parseError(response);
  return (await response.json()) as CaptureDetails;
}

export async function submitCapture(token: string, formData: FormData): Promise<CaptureSubmitResult> {
  let response: Response;
  try {
    response = await fetch(CAPTURE_API_PATH, {
      method: "POST",
      headers: { authorization: `Capture ${token}` },
      body: formData,
      cache: "no-store",
    });
  } catch {
    throw new CaptureError("No se pudo enviar. Revisa la señal e intenta de nuevo; el enlace sigue sirviendo.");
  }
  if (!response.ok)
    throw await parseError(response);
  return (await response.json()) as CaptureSubmitResult;
}
