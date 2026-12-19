"use client";

import { useCallback, useEffect, useState } from "react";
import { UNEXPECTED_ERROR_MESSAGE } from "../api";

interface UseAsyncDataReturn<T> {
  data: T | null;
  error: string | null;
  isLoading: boolean;
  reload: () => void;
  setData: (data: T) => void;
}

export function useAsyncData<T>(load: () => Promise<T>): UseAsyncDataReturn<T> {
  const [data, setData] = useState<T | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [reloadCount, setReloadCount] = useState(0);

  useEffect(() => {
    let isCurrent = true;
    setIsLoading(true);
    setError(null);

    load()
      .then((loadedData) => {
        if (isCurrent)
          setData(loadedData);
      })
      .catch((caughtError: unknown) => {
        if (isCurrent)
          setError(caughtError instanceof Error ? caughtError.message : UNEXPECTED_ERROR_MESSAGE);
      })
      .finally(() => {
        if (isCurrent)
          setIsLoading(false);
      });

    return () => {
      isCurrent = false;
    };
  }, [load, reloadCount]);

  const reload = useCallback(() => setReloadCount((count) => count + 1), []);

  return { data, error, isLoading, reload, setData };
}
