export type ToastTone = "info" | "success" | "error";

export interface ToastOptions {
  title: string;
  message?: string;
  tone?: ToastTone;
  durationMs?: number;
}

export interface ToastItem extends ToastOptions {
  id: string;
  tone: ToastTone;
}
