"use client";

import { Printer } from "lucide-react";

export function PrintButton() {
  return (
    <button
      type="button"
      aria-label="Imprimir"
      title="Imprimir o guardar como PDF"
      onClick={() => window.print()}
      className="flex h-11 w-11 items-center justify-center rounded-full border border-line/15 bg-elevated text-content-muted shadow-sm outline-none transition-colors duration-150 hover:border-line/25 hover:text-content-strong focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"
    >
      <Printer className="h-[18px] w-[18px]" aria-hidden />
    </button>
  );
}
