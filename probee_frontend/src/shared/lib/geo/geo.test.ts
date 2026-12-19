import { calculateDistanceMeters } from "./calculate-distance";
import { formatDistance } from "./format-distance";

describe("calculateDistanceMeters", () => {
  it("measures points 100 m apart within one meter", () => {
    const latitudeOffset = 100 / 111_194.9266;

    const distance = calculateDistanceMeters(-33.4489, -70.6693, -33.4489 + latitudeOffset, -70.6693);

    expect(Math.abs(distance - 100)).toBeLessThanOrEqual(1);
  });

  it("is zero for the same point", () => {
    expect(calculateDistanceMeters(-33, -70, -33, -70)).toBe(0);
  });
});

describe("formatDistance", () => {
  it("uses meters below one kilometer", () => {
    expect(formatDistance(34.4)).toBe("34 m");
  });

  it("uses kilometers with a decimal comma from one kilometer", () => {
    expect(formatDistance(2001)).toBe("2 km");
    expect(formatDistance(2350)).toBe("2,4 km");
  });
});
