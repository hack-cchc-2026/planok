import { COMMENT_MAX_LENGTH } from "../lib";

interface CommentFieldProps {
  value: string;
  onChange: (comment: string) => void;
}

export function CommentField({ value, onChange }: CommentFieldProps) {
  return (
    <section className="flex flex-col gap-2">
      <div className="flex items-baseline justify-between gap-2">
        <label htmlFor="audit-comment" className="text-base font-semibold text-content-strong">
          Comentario
          {" "}
          <span className="font-normal text-content-muted">(opcional)</span>
        </label>
        <span className="tabular text-sm text-content-muted">
          {`${value.length} / ${COMMENT_MAX_LENGTH}`}
        </span>
      </div>
      <textarea
        id="audit-comment"
        value={value}
        maxLength={COMMENT_MAX_LENGTH}
        rows={3}
        onChange={(event) => onChange(event.target.value)}
        className="w-full rounded-xl border border-line/15 bg-surface p-3 text-base text-content-strong focus-visible:outline-2 focus-visible:outline-accent md:text-sm"
      />
    </section>
  );
}
