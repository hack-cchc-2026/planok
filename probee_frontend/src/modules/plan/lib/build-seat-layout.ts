import type { FloorPlan } from "@/types";

export const SEAT_WIDTH = 20;
export const SEAT_HEIGHT = 18;

const ROW_LABELS = ["A", "B", "C", "D", "E", "F"] as const;
const SEAT_BLOCKS = [7, 8, 7] as const;
const SEAT_GAP = 5;
const AISLE_WIDTH = 52;
const ROW_SPACING = 36;
const ARC_DEPTH = 16;
const FIRST_ROW_OFFSET = 66;
const ROW_LABEL_OFFSET = 28;
const AISLE_MARGIN = 8;
const AISLE_TOP_OFFSET = 18;

export interface SeatPosition {
  x: number;
  y: number;
}

export interface SeatRowLabel {
  label: string;
  y: number;
}

export interface SeatLayout {
  seats: SeatPosition[];
  rowLabels: SeatRowLabel[];
  leftLabelX: number;
  rightLabelX: number;
  aisleLineXs: number[];
  aisleLineTop: number;
  aisleLineHeight: number;
}

export function buildSeatLayout(rect: FloorPlan): SeatLayout {
  const centerX = rect.left + rect.width / 2;
  const firstRowY = rect.top + FIRST_ROW_OFFSET;

  const blockWidths = SEAT_BLOCKS.map((count) => count * (SEAT_WIDTH + SEAT_GAP) - SEAT_GAP);
  const totalWidth = blockWidths.reduce((sum, blockWidth) => sum + blockWidth, 0) + AISLE_WIDTH * 2;
  const startX = centerX - totalWidth / 2;

  const blockStarts: number[] = [];
  let nextBlockStart = startX;

  for (const blockWidth of blockWidths) {
    blockStarts.push(nextBlockStart);
    nextBlockStart += blockWidth + AISLE_WIDTH;
  }

  const seats: SeatPosition[] = [];

  ROW_LABELS.forEach((_, rowIndex) => {
    SEAT_BLOCKS.forEach((seatCount, blockIndex) => {
      for (let seatIndex = 0; seatIndex < seatCount; seatIndex += 1) {
        const seatX = (blockStarts[blockIndex] ?? 0) + seatIndex * (SEAT_WIDTH + SEAT_GAP);
        const distanceFromCenter = (seatX + SEAT_WIDTH / 2 - centerX) / (totalWidth / 2);

        seats.push({
          x: seatX,
          y: firstRowY + rowIndex * ROW_SPACING + ARC_DEPTH * distanceFromCenter ** 2,
        });
      }
    });
  });

  return {
    seats,
    rowLabels: ROW_LABELS.map((label, rowIndex) => ({
      label,
      y: firstRowY + rowIndex * ROW_SPACING + 14,
    })),
    leftLabelX: startX - ROW_LABEL_OFFSET,
    rightLabelX: startX + totalWidth + ROW_LABEL_OFFSET,
    aisleLineXs: [
      (blockStarts[0] ?? 0) + (blockWidths[0] ?? 0) + AISLE_MARGIN,
      (blockStarts[1] ?? 0) + (blockWidths[1] ?? 0) + AISLE_MARGIN,
    ],
    aisleLineTop: firstRowY - AISLE_TOP_OFFSET,
    aisleLineHeight: ROW_SPACING * ROW_LABELS.length + 4,
  };
}
