import { BUILDING_BOUNDS } from "../../lib";

const WALL_COLOR = "#1e293b";
const ENTRANCE_LEFT = 400;
const ENTRANCE_RIGHT = 600;
const WING_WIDTH = 140;
const STAGE_FRONT_Y = 202;

export function BuildingShell() {
  const { left, top, right, bottom } = BUILDING_BOUNDS;
  const wingHeight = STAGE_FRONT_Y - top;

  return (
    <g fill="none" stroke={WALL_COLOR} strokeLinecap="square" strokeLinejoin="miter">
      <rect x={left} y={top} width={right - left} height={bottom - top} fill="#fbfdff" stroke="none" />
      <rect x={left} y={top} width={WING_WIDTH} height={wingHeight} fill="url(#plan-wing)" stroke="none" />
      <rect x={right - WING_WIDTH} y={top} width={WING_WIDTH} height={wingHeight} fill="url(#plan-wing)" stroke="none" />

      <path
        d={`M${ENTRANCE_RIGHT} ${bottom}H${right}V${top}H${left}V${bottom}H${ENTRANCE_LEFT}`}
        strokeWidth={9}
      />
      <path d={`M${left + WING_WIDTH} ${top}V${STAGE_FRONT_Y}H${right - WING_WIDTH}V${top}`} strokeWidth={5} />
      <path d={`M${left} 522H${right}`} strokeWidth={4} />
      <path d={`M350 522V${bottom}M650 522V560M650 600V${bottom}`} strokeWidth={5} />
    </g>
  );
}
