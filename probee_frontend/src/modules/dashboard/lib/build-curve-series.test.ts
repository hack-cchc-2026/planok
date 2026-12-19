import { buildCurveSeries } from "./build-curve-series";

describe("buildCurveSeries", () => {
  it("hides the actual value for days after today", () => {
    const series = buildCurveSeries(
      [
        { day: "2026-12-17", planned: 40, actual: 27 },
        { day: "2026-12-18", planned: 59, actual: 27 },
        { day: "2026-12-19", planned: 74, actual: 27 },
      ],
      "2026-12-18",
    );

    expect(series.map((point) => point.actual)).toEqual([27, 27, null]);
    expect(series.map((point) => point.planned)).toEqual([40, 59, 74]);
  });
});
