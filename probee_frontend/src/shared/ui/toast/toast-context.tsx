"use client";

import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useRef,
  useState,
  type ReactNode,
} from "react";

import { ToastViewport } from "./ToastViewport";
import type { ToastItem, ToastOptions } from "./toast-types";

const DEFAULT_DURATION_MS = 6000;

interface ToastContextValue {
  showToast: (options: ToastOptions) => void;
}

const ToastContext = createContext<ToastContextValue | null>(null);

interface ToastProviderProps {
  children: ReactNode;
}

export function ToastProvider({ children }: ToastProviderProps) {
  const [toasts, setToasts] = useState<ToastItem[]>([]);
  const timersRef = useRef(new Map<string, ReturnType<typeof setTimeout>>());

  const dismissToast = useCallback((toastId: string) => {
    const timer = timersRef.current.get(toastId);

    if (timer)
      clearTimeout(timer);

    timersRef.current.delete(toastId);
    setToasts((current) => current.filter((toast) => toast.id !== toastId));
  }, []);

  const showToast = useCallback((options: ToastOptions) => {
    const toastId = crypto.randomUUID();
    const toast: ToastItem = { id: toastId, tone: "info", ...options };

    setToasts((current) => [...current, toast]);
    timersRef.current.set(
      toastId,
      setTimeout(() => dismissToast(toastId), options.durationMs ?? DEFAULT_DURATION_MS),
    );
  }, [dismissToast]);

  useEffect(() => {
    const timers = timersRef.current;

    return () => timers.forEach((timer) => clearTimeout(timer));
  }, []);

  const value = useMemo(() => ({ showToast }), [showToast]);

  return (
    <ToastContext.Provider value={value}>
      {children}
      <ToastViewport toasts={toasts} onDismiss={dismissToast} />
    </ToastContext.Provider>
  );
}

export function useToast(): ToastContextValue {
  const context = useContext(ToastContext);

  if (!context)
    throw new Error("useToast must be used inside ToastProvider");

  return context;
}
