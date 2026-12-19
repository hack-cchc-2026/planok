import { formatDecimal } from "./format-decimal";
import { formatLongDate } from "./format-long-date";
import { formatShortDate } from "./format-short-date";

describe("formatDecimal", () => {
  it("uses a decimal comma", () => {
    expect(formatDecimal(1.2)).toBe("1,2");
  });

  it("drops a zero decimal", () => {
    expect(formatDecimal(3)).toBe("3");
  });
});

describe("formatShortDate", () => {
  it("formats an ISO date in Spanish", () => {
    expect(formatShortDate("2026-12-18")).toBe("18 dic");
  });

  it("removes the leading zero from the day", () => {
    expect(formatShortDate("2026-12-05")).toBe("5 dic");
  });
});

describe("formatLongDate", () => {
  it("includes the year", () => {
    expect(formatLongDate("2026-12-18")).toBe("18 dic 2026");
  });
});
