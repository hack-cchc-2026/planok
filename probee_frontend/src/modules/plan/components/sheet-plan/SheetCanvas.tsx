"use client";

import type { ReactNode } from "react";

import type { PlanSheet } from "@/types";

interface SheetCanvasProps {
  sheet: PlanSheet;
  visibleLayerIds: ReadonlySet<string>;
  /** 1 es el ancho del panel; 2 la duplica y se recorre con scroll. */
  zoom: number;
  children?: ReactNode;
}

/** La planta con sus capas encima ("multiplicar": el blanco de la capa deja ver la planta) y lo que se dibuje sobre ella. */
export function SheetCanvas({ sheet, visibleLayerIds, zoom, children }: SheetCanvasProps) {
  return (
    <div className="flex min-h-0 flex-col overflow-auto xl:max-h-[75vh] rounded-2xl border border-line/[0.08] bg-white shadow-card [justify-content:safe_center]">
      <div
        className="relative shrink-0"
        style={{ width: `${zoom * 100}%`, aspectRatio: `${sheet.width} / ${sheet.height}` }}
      >
        {/* eslint-disable-next-line @next/next/no-img-element -- imagen firmada del servidor, sin optimizar */}
        <img src={sheet.imageUrl} alt={`Lámina ${sheet.name}`} className="absolute inset-0 h-full w-full select-none" draggable={false} />
        {sheet.layers.filter((layer) => visibleLayerIds.has(layer.id)).map((layer) => (
          // eslint-disable-next-line @next/next/no-img-element -- imagen firmada del servidor, sin optimizar
          <img
            key={layer.id}
            src={layer.imageUrl}
            alt={`Capa ${layer.name}`}
            className="pointer-events-none absolute inset-0 h-full w-full select-none mix-blend-multiply"
            draggable={false}
          />
        ))}
        {children}
      </div>
    </div>
  );
}
