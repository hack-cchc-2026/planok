import { ArrowUpRight, ClipboardCheck, Clock3, TrendingUp, type LucideIcon } from "lucide-react";

interface Suggestion {
  icon: LucideIcon;
  title: string;
  prompt: string;
}

const SUGGESTIONS: Suggestion[] = [
  { icon: TrendingUp, title: "Avance de la obra", prompt: "¿Cómo va el avance de la obra?" },
  { icon: Clock3, title: "Partidas atrasadas", prompt: "¿Qué partidas están atrasadas?" },
  { icon: ClipboardCheck, title: "Evidencias por revisar", prompt: "¿Qué evidencias están pendientes de revisión?" },
];

interface SuggestionCardsProps {
  onSelect: (prompt: string) => void;
}

export function SuggestionCards({ onSelect }: SuggestionCardsProps) {
  return (
    <ul className="grid w-full grid-cols-1 gap-3 xl:grid-cols-3">
      {SUGGESTIONS.map(({ icon: Icon, title, prompt }) => (
        <li key={prompt} className="flex">
          <button
            type="button"
            onClick={() => onSelect(prompt)}
            className="group flex w-full flex-row items-center gap-3 rounded-2xl border border-line/10 bg-surface p-3 text-left xl:flex-col xl:items-stretch xl:p-4 shadow-card outline-none transition-[transform,box-shadow,border-color] duration-150 hover:-translate-y-0.5 hover:border-brand-200 hover:shadow-raised focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"
          >
            <span className="flex shrink-0 items-center justify-between">
              <span className="flex h-10 w-10 items-center justify-center rounded-xl bg-brand-50 text-brand-700 ring-1 ring-inset ring-brand-600/15">
                <Icon className="h-5 w-5" aria-hidden />
              </span>
              <ArrowUpRight className="hidden h-5 w-5 text-content-faint xl:block transition-colors group-hover:text-brand-600" aria-hidden />
            </span>
            <span className="flex min-w-0 flex-col gap-0.5 xl:gap-1">
              <span className="text-base font-semibold text-content-strong md:text-sm">{title}</span>
              <span className="hidden text-base text-content-muted xl:block md:text-sm">{prompt}</span>
            </span>
          </button>
        </li>
      ))}
    </ul>
  );
}
