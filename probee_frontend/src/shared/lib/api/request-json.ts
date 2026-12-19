import type { Actor } from "@/types";

import { ApiError } from "./api-error";
import {
  CONNECTION_ERROR_MESSAGE,
  UNEXPECTED_ERROR_MESSAGE,
} from "./api-error-messages";

export const ROLE_HEADER = "X-Role";
export const NAME_HEADER = "X-Name";
const CONTENT_TYPE_HEADER = "Content-Type";
const JSON_CONTENT_TYPE = "application/json";

interface ErrorBody {
  error?: string;
}

interface RequestOptions {
  method?: "GET" | "POST" | "PATCH";
  body?: FormData;
  json?: unknown;
}

export async function requestJson<T>(
  path: string,
  actor: Actor | null,
  options: RequestOptions = {},
): Promise<T> {
  const headers: Record<string, string> = {};

  if (actor) {
    headers[ROLE_HEADER] = actor.role;
    headers[NAME_HEADER] = actor.name;
  }

  if (options.json !== undefined)
    headers[CONTENT_TYPE_HEADER] = JSON_CONTENT_TYPE;

  let response: Response;

  try {
    response = await fetch(path, {
      method: options.method ?? "GET",
      headers,
      body: options.json !== undefined ? JSON.stringify(options.json) : options.body,
      cache: "no-store",
    });
  } catch {
    throw new ApiError(0, CONNECTION_ERROR_MESSAGE);
  }

  if (!response.ok) {
    const body = (await response.json().catch(() => ({}))) as ErrorBody;

    throw new ApiError(response.status, body.error ?? UNEXPECTED_ERROR_MESSAGE);
  }

  return (await response.json()) as T;
}
