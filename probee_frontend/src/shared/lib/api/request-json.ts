import { ApiError } from "./api-error";
import {
  CONNECTION_ERROR_MESSAGE,
  messageForStatus,
} from "./api-error-messages";
import { HTTP_STATUS } from "./http-status";

export const AUTHORIZATION_HEADER = "Authorization";

interface ErrorBody {
  error?: string;
  field?: string;
}

export interface RequestOptions {
  method?: "GET" | "POST" | "PATCH" | "PUT" | "DELETE";
  body?: unknown;
  /** Alias de body para cuerpos JSON (lo usan los data sources). */
  json?: unknown;
  token?: string | null;
  onUnauthorized?: () => void;
}

export async function requestJson<T>(path: string, options: RequestOptions = {}): Promise<T> {
  const { method = "GET", token, onUnauthorized } = options;
  const body = options.json !== undefined ? options.json : options.body;
  const headers: Record<string, string> = {};

  if (token)
    headers[AUTHORIZATION_HEADER] = `Bearer ${token}`;
  const isFormData = typeof FormData !== "undefined" && body instanceof FormData;
  if (body !== undefined && !isFormData)
    headers["content-type"] = "application/json";

  let response: Response;
  try {
    response = await fetch(path, {
      method,
      headers,
      body: body === undefined ? undefined : isFormData ? body : JSON.stringify(body),
      cache: "no-store",
    });
  } catch {
    throw new ApiError(0, CONNECTION_ERROR_MESSAGE);
  }

  if (!response.ok) {
    const errorBody = (await response.json().catch(() => ({}))) as ErrorBody;
    if (response.status === HTTP_STATUS.UNAUTHORIZED && token)
      onUnauthorized?.();
    throw new ApiError(
      response.status,
      errorBody.error ?? messageForStatus(response.status),
      errorBody.field,
    );
  }

  if (response.status === 204)
    return undefined as T;

  return (await response.json()) as T;
}
