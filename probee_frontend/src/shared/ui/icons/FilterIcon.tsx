import type { SVGProps } from "react";

// Ícono de línea: embudo de filtros (control de la lista de usuarios).
export function FilterIcon(props: SVGProps<SVGSVGElement>) {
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
      <path d="M4 5h16l-6.4 7.5V19l-3.2 1.6v-8.1L4 5Z" />
    </svg>
  );
}
