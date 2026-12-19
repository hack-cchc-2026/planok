export function FloorPlanDefs() {
  return (
    <defs>
      <pattern id="plan-wood" width="14" height="14" patternUnits="userSpaceOnUse">
        <rect width="14" height="14" fill="#f3e9d8" />
        <path d="M0 7h14" stroke="#d9c7a6" strokeWidth="1" />
        <path d="M5 0v7M10 7v7" stroke="#e4d5b8" strokeWidth="1" />
      </pattern>

      <pattern id="plan-carpet" width="10" height="10" patternUnits="userSpaceOnUse">
        <rect width="10" height="10" fill="#eef2fb" />
        <circle cx="2.5" cy="2.5" r="0.9" fill="#c5d0ea" />
        <circle cx="7.5" cy="7.5" r="0.9" fill="#c5d0ea" />
      </pattern>

      <pattern id="plan-wing" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
        <rect width="10" height="10" fill="#f1f5f9" />
        <path d="M0 0v10" stroke="#cbd5e1" strokeWidth="1.5" />
      </pattern>

      <pattern id="plan-curtain" width="8" height="8" patternUnits="userSpaceOnUse">
        <rect width="8" height="8" fill="#e7c9c9" />
        <path d="M0 0v8" stroke="#c99a9a" strokeWidth="2" />
      </pattern>

      <pattern id="plan-late" width="14" height="14" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
        <path d="M0 0v14" stroke="#dc2626" strokeOpacity="0.22" strokeWidth="4" />
      </pattern>

      <pattern id="plan-mat" width="8" height="8" patternUnits="userSpaceOnUse">
        <rect width="8" height="8" fill="#e2e8f0" />
        <path d="M0 8L8 0" stroke="#94a3b8" strokeWidth="1" />
      </pattern>

      <marker id="plan-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
        <path d="M0 0L10 5L0 10z" fill="#15803d" />
      </marker>

      <marker id="plan-dim-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse">
        <path d="M0 1L10 5L0 9" fill="none" stroke="#475569" strokeWidth="1.4" />
      </marker>

      <filter id="plan-glow" x="-20%" y="-20%" width="140%" height="140%">
        <feDropShadow dx="0" dy="3" stdDeviation="5" floodColor="#1d4ed8" floodOpacity="0.28" />
      </filter>
    </defs>
  );
}
