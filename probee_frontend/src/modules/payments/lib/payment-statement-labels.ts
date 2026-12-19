import type { StatusTone } from "@/shared/lib/constants";
import type { PaymentMode, PaymentStatementStatus } from "@/types";

export const PAYMENT_STATEMENT_STATUS_LABELS: Record<PaymentStatementStatus, string> = {
  borrador: "Borrador",
  enviado: "Enviado al mandante",
  aprobado: "Aprobado",
  observado: "Observado",
};

export const PAYMENT_STATEMENT_STATUS_TONES: Record<PaymentStatementStatus, StatusTone> = {
  borrador: "neutral",
  enviado: "warning",
  aprobado: "success",
  observado: "danger",
};

export const PAYMENT_MODE_LABELS: Record<PaymentMode, string> = {
  hito: "Por hito: la partida se paga entera cuando se verifica",
  parcial: "Por avance parcial: se paga el % verificado en terreno",
};

export const PAYMENT_MODE_SHORT_LABELS: Record<PaymentMode, string> = {
  hito: "Pago por hito",
  parcial: "Pago por avance parcial",
};
