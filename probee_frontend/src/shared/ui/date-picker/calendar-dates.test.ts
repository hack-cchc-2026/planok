import { describe, expect, it } from "vitest";

import {
  addDays,
  buildCalendarDays,
  formatDisplayDate,
  formatMonthLabel,
  parseIsoDate,
  shiftMonth,
  todayIso,
} from "./calendar-dates";

describe("calendar dates", () => {
  it("builds six weeks starting on Monday", () => {
    const days = buildCalendarDays({ year: 2027, monthIndex: 2 });

    expect(days).toHaveLength(42);
    expect(days[0]).toEqual({ iso: "2027-03-01", day: 1, isCurrentMonth: true });
    expect(days.filter((day) => day.isCurrentMonth)).toHaveLength(31);
  });

  it("fills the first week with the previous month", () => {
    const days = buildCalendarDays({ year: 2026, monthIndex: 11 });

    expect(days[0]).toEqual({ iso: "2026-11-30", day: 30, isCurrentMonth: false });
    expect(days[1]?.iso).toBe("2026-12-01");
  });

  it("moves days and months across year boundaries", () => {
    expect(addDays("2026-12-31", 1)).toBe("2027-01-01");
    expect(addDays("2027-03-01", -7)).toBe("2027-02-22");
    expect(shiftMonth({ year: 2026, monthIndex: 11 }, 1)).toEqual({ year: 2027, monthIndex: 0 });
    expect(shiftMonth({ year: 2027, monthIndex: 0 }, -1)).toEqual({ year: 2026, monthIndex: 11 });
  });

  it("parses only full ISO dates", () => {
    expect(parseIsoDate("2027-03-15")).toEqual({ year: 2027, monthIndex: 2, day: 15 });
    expect(parseIsoDate("")).toBeNull();
    expect(parseIsoDate("15/03/2027")).toBeNull();
  });

  it("formats labels in Spanish", () => {
    expect(formatMonthLabel({ year: 2027, monthIndex: 2 })).toBe("Marzo 2027");
    expect(formatDisplayDate("2027-03-01")).toBe("01 mar 2027");
    expect(formatDisplayDate("2028-09-26")).toBe("26 sep 2028");
    expect(formatDisplayDate("")).toBe("");
  });

  it("takes today from the local calendar date", () => {
    expect(todayIso(new Date(2027, 2, 5, 23, 30))).toBe("2027-03-05");
  });
});
