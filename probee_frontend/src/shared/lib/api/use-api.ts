"use client";

import { useCallback } from "react";
import { useSession } from "../session";
import { requestJson, type RequestOptions } from "./request-json";

const API_BASE_PATH = "/api";

/** Llamadas a la API con el token de la sesión. Un 401 cierra la sesión. */
export function useApi() {
  const { session, signOut } = useSession();
  const token = session?.accessToken ?? null;

  return useCallback(
    <T,>(path: string, options: Omit<RequestOptions, "token" | "onUnauthorized"> = {}) =>
      requestJson<T>(`${API_BASE_PATH}${path}`, { ...options, token, onUnauthorized: signOut }),
    [token, signOut],
  );
}
