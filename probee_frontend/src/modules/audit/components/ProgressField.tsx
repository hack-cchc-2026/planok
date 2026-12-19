interface ProgressFieldProps {
  value: string;
  isRequired: boolean;
  onChange: (value: string) => void;
}

/** % de la partida que se ve ejecutado; con él se paga en proyectos por avance parcial. */
export function ProgressField({ value, isRequired, onChange }: ProgressFieldProps) {
  return (
    <section className="flex flex-col gap-2">
      <label htmlFor="audit-progress" className="text-base font-semibold text-content-strong">
        Avance que se ve ejecutado
        {" "}
        <span className="font-normal text-content-muted">{isRequired ? "(1 a 100 %)" : "(opcional)"}</span>
      </label>
      <div className="flex items-center gap-2">
        <input
          id="audit-progress"
          inputMode="decimal"
          value={value}
          placeholder="Por ejemplo, 60"
          aria-describedby="audit-progress-hint"
          onChange={(event) => onChange(event.target.value)}
          className="h-12 w-32 rounded-xl border border-line/15 bg-surface px-3 text-base text-content-strong focus-visible:outline-2 focus-visible:outline-accent md:h-11 md:text-sm"
        />
        <span className="text-base text-content-muted md:text-sm">%</span>
      </div>
      <p id="audit-progress-hint" className="text-sm text-content-muted">
        Este proyecto paga por avance parcial: se paga el % que verifica el revisor.
      </p>
    </section>
  );
}
