interface CriteriaChecklistProps {
  criteria: string[];
  criteriaMet: string[];
  onToggle: (criterion: string) => void;
}

export function CriteriaChecklist({ criteria, criteriaMet, onToggle }: CriteriaChecklistProps) {
  return (
    <section aria-labelledby="criteria-check-title" className="flex flex-col gap-2">
      <h2 id="criteria-check-title" className="text-base font-semibold text-content-strong">
        Criterios de calidad
      </h2>
      <ul className="flex flex-col gap-2">
        {criteria.map((criterion) => (
          <li key={criterion}>
            <label className="flex min-h-12 cursor-pointer items-center gap-3 rounded-xl border border-line/10 bg-surface px-3 text-base text-content-strong md:text-sm">
              <input
                type="checkbox"
                checked={criteriaMet.includes(criterion)}
                onChange={() => onToggle(criterion)}
                className="h-5 w-5 accent-brand-600"
              />
              {criterion}
            </label>
          </li>
        ))}
      </ul>
    </section>
  );
}
