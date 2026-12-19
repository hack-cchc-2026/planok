"use client";

import { useCallback } from "react";

import { useDataSource } from "@/shared/lib/data-source";
import { useAsyncData } from "@/shared/lib/hooks";

/** Estados de pago del proyecto elegido; la fuente de datos cambia con el proyecto y se recargan solos. */
export function usePaymentStatements() {
  const dataSource = useDataSource();
  const load = useCallback(() => dataSource.listPaymentStatements(), [dataSource]);

  return useAsyncData(load);
}

export function usePaymentStatement(statementId: string | null) {
  const dataSource = useDataSource();
  const load = useCallback(
    () => dataSource.getPaymentStatement(statementId ?? ""),
    [dataSource, statementId],
  );

  return useAsyncData(load, statementId !== null);
}
