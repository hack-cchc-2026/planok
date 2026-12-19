import { buildCurveChart, type ChartSize } from "./build-curve-chart";

const SIZE: ChartSize = {
  width: 300,
  height: 200,
  paddingLeft: 40,
  paddingRight: 10,
  paddingTop: 10,
  paddingBottom: 30,
};

const CURVE = [
  { day: "2026-12-10", planned: 10, actual: 10 },
  { day: "2026-12-14", planned: 50, actual: 20 },
  { day: "2026-12-20", planned: 100, actual: 20 },
];

describe("buildCurveChart", () => {
  it("returns null for an empty curve", () => {
    expect(buildCurveChart([], "2026-12-18", SIZE)).toBeNull();
  });

  it("builds the planned path through every point", () => {
    const chart = buildCurveChart(CURVE, "2026-12-18", SIZE);

    expect(chart?.plannedPath).toBe("M40.0,154.0 L140.0,90.0 L290.0,10.0");
  });

  it("stops the actual path at today", () => {
    const chart = buildCurveChart(CURVE, "2026-12-18", SIZE);

    expect(chart?.actualPath).toBe("M40.0,154.0 L140.0,138.0");
  });

  it("places the today marker inside the plot", () => {
    const chart = buildCurveChart(CURVE, "2026-12-15", SIZE);

    expect(chart?.todayX).toBeCloseTo(40 + (5 / 10) * 250);
  });

  it("omits the today marker when today is outside the curve", () => {
    const chart = buildCurveChart(CURVE, "2026-12-30", SIZE);

    expect(chart?.todayX).toBeNull();
  });
});
