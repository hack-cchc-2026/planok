"use client";

import { Printer } from "lucide-react";

import { Button } from "@/shared/ui";

export function PrintButton() {
  return (
    <Button onClick={() => window.print()} className="w-full md:w-auto">
      <Printer className="h-5 w-5" aria-hidden />
      Imprimir
    </Button>
  );
}
