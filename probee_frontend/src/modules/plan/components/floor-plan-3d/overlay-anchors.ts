export interface OverlayAnchor {
  id: string;
  position: [number, number, number];
  isCentered: boolean;
}

export type OverlayElementMap = Map<string, HTMLElement>;
