import { buildSeatLayout } from "./build-seat-layout";

const STALLS_RECT = { left: 80, top: 222, width: 840, height: 292 };

describe("buildSeatLayout", () => {
  const layout = buildSeatLayout(STALLS_RECT);

  it("places 22 seats in each of the six rows", () => {
    expect(layout.seats).toHaveLength(6 * 22);
    expect(layout.rowLabels.map((row) => row.label)).toEqual(["A", "B", "C", "D", "E", "F"]);
  });

  it("keeps every seat inside the zone", () => {
    for (const seat of layout.seats) {
      expect(seat.x).toBeGreaterThanOrEqual(STALLS_RECT.left);
      expect(seat.x + 20).toBeLessThanOrEqual(STALLS_RECT.left + STALLS_RECT.width);
      expect(seat.y + 18).toBeLessThanOrEqual(STALLS_RECT.top + STALLS_RECT.height);
    }
  });

  it("curves the rows so the center seats sit closest to the stage", () => {
    const firstRowSeats = layout.seats.slice(0, 22);
    const centerSeat = firstRowSeats[10];
    const edgeSeat = firstRowSeats[0];

    expect(centerSeat?.y).toBeLessThan(edgeSeat?.y ?? 0);
  });

  it("puts the row labels on both sides of the seats", () => {
    const minSeatX = Math.min(...layout.seats.map((seat) => seat.x));
    const maxSeatX = Math.max(...layout.seats.map((seat) => seat.x + 20));

    expect(layout.leftLabelX).toBeLessThan(minSeatX);
    expect(layout.rightLabelX).toBeGreaterThan(maxSeatX);
  });
});
