interface KpiCardProps {
  label: string;
  value: string;
  hint?: string;
}

export function KpiCard({ label, value, hint }: KpiCardProps) {
  return (
    <div className="flex flex-col gap-1 rounded-lg border border-gray-200 p-4">
      <p className="text-base text-gray-700">{label}</p>
      <p className="text-3xl font-semibold text-gray-900">{value}</p>
      {hint && <p className="text-base text-gray-700">{hint}</p>}
    </div>
  );
}
