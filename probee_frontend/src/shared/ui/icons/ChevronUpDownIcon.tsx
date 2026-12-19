import type { SVGProps } from "react";

// Ícono de línea: control que abre un menú (dos chevrones apilados). Usado en el bloque de usuario.
export function ChevronUpDownIcon(props: SVGProps<SVGSVGElement>) {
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
      <path d="m8 10 4-4 4 4" />
      <path d="m8 14 4 4 4-4" />
    </svg>
  );
}
