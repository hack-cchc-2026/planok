import { PLAN_CENTER, segmentToBox, toWorldPosition, WALL_SEGMENTS } from "./plan-3d-geometry";

describe("toWorldPosition", () => {
  it("centers the plan on the origin", () => {
    expect(toWorldPosition(PLAN_CENTER.x, PLAN_CENTER.y)).toEqual([0, 0]);
  });
});

describe("segmentToBox", () => {
  it("builds a horizontal wall extended by its thickness", () => {
    const box = segmentToBox({ x1: 100, y1: 347, x2: 300, y2: 347, thickness: 10 }, 50);

    expect(box.size).toEqual([210, 50, 10]);
    expect(box.position).toEqual([-300, 25, 0]);
  });

  it("builds a vertical wall extended by its thickness", () => {
    const box = segmentToBox({ x1: 500, y1: 247, x2: 500, y2: 447, thickness: 8 }, 40);

    expect(box.size).toEqual([8, 40, 208]);
    expect(box.position).toEqual([0, 20, 0]);
  });

  it("only uses axis aligned walls", () => {
    for (const segment of WALL_SEGMENTS)
      expect(segment.x1 === segment.x2 || segment.y1 === segment.y2).toBe(true);
  });
});
