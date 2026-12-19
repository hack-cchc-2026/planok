import { describeDueDate } from "./describe-due-date";

describe("describeDueDate", () => {
  it("describes a date that is today", () => {
    expect(describeDueDate("2026-12-18", "2026-12-18")).toEqual({
      label: "Vence hoy",
      isOverdue: false,
    });
  });

  it("describes a future date in singular and plural", () => {
    expect(describeDueDate("2026-12-19", "2026-12-18").label).toBe("Vence en 1 día");
    expect(describeDueDate("2026-12-21", "2026-12-18").label).toBe("Vence en 3 días");
  });

  it("flags past dates as overdue", () => {
    expect(describeDueDate("2026-12-16", "2026-12-18")).toEqual({
      label: "Venció hace 2 días",
      isOverdue: true,
    });
  });
});
