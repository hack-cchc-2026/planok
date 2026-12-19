import type { ReactNode } from "react";

interface OverlayItemProps {
  id: string;
  onRegister: (id: string, element: HTMLElement | null) => void;
  children: ReactNode;
}

export function OverlayItem({ id, onRegister, children }: OverlayItemProps) {
  return (
    <div
      ref={(element) => onRegister(id, element)}
      className="pointer-events-auto absolute left-0 top-0 will-change-transform"
      style={{ visibility: "hidden" }}
    >
      {children}
    </div>
  );
}
