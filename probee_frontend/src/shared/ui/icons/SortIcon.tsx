import type { SVGProps } from "react";

// Ícono de línea: ordenar (dos flechas opuestas). Control de la lista de usuarios.
export function SortIcon(props: SVGProps<SVGSVGElement>) {
  return (
    <svg
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.75"
      strokeLinecap="round"
      strokeLinejoin="round"
      width="24"
      height="24"
      aria-hidden
      {...props}
    >
      <path d="M7 4v16" />
      <path d="m3.5 7.5 3.5-3.5 3.5 3.5" />
      <path d="M17 20V4" />
      <path d="m20.5 16.5-3.5 3.5-3.5-3.5" />
    </svg>
  );
}
