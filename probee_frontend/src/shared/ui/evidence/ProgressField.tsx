interface ProgressFieldProps {
  id?: string;
  value: string;
  onChange: (value: string) => void;
}

/** % de la partida que se ve ejecutado; con él se paga en proyectos por avance parcial. */
export function ProgressField({ id = "audit-progress", value, onChange }: ProgressFieldProps) {
  return (
    <section className="flex flex-col gap-2">
      <label htmlFor={id} className="text-base font-semibold text-content-strong">
        Avance de la partida (%)
        {" "}
        <span className="font-normal text-content-muted">(opcional, 0 a 100)</span>
      </label>
      <div className="flex items-center gap-2">
        <input
          id={id}
          inputMode="decimal"
          value={value}
          placeholder="Por ejemplo, 60"
          aria-describedby={`${id}-hint`}
          onChange={(event) => onChange(event.target.value)}
          className="h-12 w-32 rounded-xl border border-line/15 bg-surface px-3 text-base text-content-strong focus-visible:outline-2 focus-visible:outline-accent md:h-11 md:text-sm"
        />
        <span className="text-base text-content-muted md:text-sm">%</span>
      </div>
      <p id={`${id}-hint`} className="text-sm text-content-muted">
        Este proyecto paga por avance parcial: se paga el % de la última evidencia aprobada. Si lo dejas vacío y cumple, cuenta como 100 %.
      </p>
    </section>
  );
}
