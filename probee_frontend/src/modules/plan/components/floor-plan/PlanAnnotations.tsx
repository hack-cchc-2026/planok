import { BUILDING_BOUNDS } from "../../lib";

const INK = "#475569";

export function PlanAnnotations() {
  const { left, top, right, bottom } = BUILDING_BOUNDS;
  const centerX = (left + right) / 2;
  const centerY = (top + bottom) / 2;

  return (
    <g fontSize={13} fill={INK} stroke={INK} strokeWidth={1.2}>
      <path d={`M${left} 14H${right}`} fill="none" markerStart="url(#plan-dim-arrow)" markerEnd="url(#plan-dim-arrow)" />
      <path d={`M${left} 8V20M${right} 8V20`} fill="none" />
      <rect x={centerX - 38} y={6} width={76} height={16} fill="#f8fafc" stroke="none" />
      <text x={centerX} y={19} textAnchor="middle" stroke="none" fontWeight={600}>
        42,0 m
      </text>

      <path d={`M24 ${top}V${bottom}`} fill="none" markerStart="url(#plan-dim-arrow)" markerEnd="url(#plan-dim-arrow)" />
      <path d={`M18 ${top}H30M18 ${bottom}H30`} fill="none" />
      <g transform={`translate(24 ${centerY}) rotate(-90)`}>
        <rect x={-38} y={-9} width={76} height={16} fill="#f8fafc" stroke="none" />
        <text y={4} textAnchor="middle" stroke="none" fontWeight={600}>
          30,0 m
        </text>
      </g>

      <g transform="translate(968 78)" stroke="none">
        <circle r={20} fill="#fff" stroke={INK} strokeWidth={1.4} />
        <path d="M0 -15L7 8L0 3L-7 8Z" fill="#0f172a" />
        <text y={-24} textAnchor="middle" fontWeight={700} fill="#0f172a">
          N
        </text>
      </g>

      <g transform={`translate(${left} 686)`} stroke="none">
        <rect x={0} y={0} width={105} height={7} fill="#1e293b" />
        <rect x={105} y={0} width={105} height={7} fill="#fff" stroke="#1e293b" strokeWidth={1.2} />
        <text x={0} y={-4} textAnchor="middle">0</text>
        <text x={105} y={-4} textAnchor="middle">5</text>
        <text x={210} y={-4} textAnchor="middle">10 m</text>
      </g>

      <g transform={`translate(${right - 250} 674)`} stroke="none">
        <rect width={250} height={34} rx={4} fill="#fff" stroke={INK} strokeWidth={1.2} />
        <path d="M168 0V34" stroke={INK} strokeWidth={1.2} />
        <text x={12} y={15} fontWeight={700} fill="#0f172a">PLANTA GENERAL</text>
        <text x={12} y={29} fontSize={11}>Auditorio · obra simulada</text>
        <text x={209} y={15} textAnchor="middle" fontWeight={700} fill="#0f172a">1:200</text>
        <text x={209} y={29} textAnchor="middle" fontSize={11}>Lámina 01</text>
      </g>
    </g>
  );
}
