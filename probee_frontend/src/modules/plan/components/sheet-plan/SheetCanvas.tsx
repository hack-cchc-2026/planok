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
    <div className="max-h-[75vh] min-h-0 self-start overflow-auto rounded-2xl border border-line/10 bg-white">
      <div
        className="relative"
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
