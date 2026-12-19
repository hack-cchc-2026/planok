"use client";

import { useCallback, useEffect, useState } from "react";

import { UNEXPECTED_ERROR_MESSAGE } from "../api";
import { DATA_CHANGED_EVENT } from "../data-source/data-change-event";

interface UseAsyncDataReturn<T> {
  data: T | null;
  error: string | null;
  isLoading: boolean;
  reload: () => void;
}

export function useAsyncData<T>(
  load: () => Promise<T>,
  isEnabled = true,
): UseAsyncDataReturn<T> {
  const [data, setData] = useState<T | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [reloadCount, setReloadCount] = useState(0);

  useEffect(() => {
    if (!isEnabled)
      return;

    let isCurrent = true;

    setIsLoading(true);
    setError(null);

    load()
      .then((loadedData) => {
        if (isCurrent)
          setData(loadedData);
      })
      .catch((caughtError: unknown) => {
        if (!isCurrent)
          return;

        const message = caughtError instanceof Error
          ? caughtError.message
          : UNEXPECTED_ERROR_MESSAGE;

        setError(message);
      })
      .finally(() => {
        if (isCurrent)
          setIsLoading(false);
      });

    return () => {
      isCurrent = false;
    };
  }, [load, isEnabled, reloadCount]);

  useEffect(() => {
    const reloadOnChange = () => setReloadCount((count) => count + 1);

    window.addEventListener(DATA_CHANGED_EVENT, reloadOnChange);

    return () => window.removeEventListener(DATA_CHANGED_EVENT, reloadOnChange);
  }, []);

  const reload = useCallback(() => setReloadCount((count) => count + 1), []);

  return { data, error, isLoading, reload };
}
