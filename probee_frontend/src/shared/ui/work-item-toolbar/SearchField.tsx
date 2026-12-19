import { SearchIcon } from "@/shared/ui/icons";

interface SearchFieldProps {
  value: string;
  onChange: (query: string) => void;
}

export function SearchField({ value, onChange }: SearchFieldProps) {
  return (
    <div className="relative min-w-0 flex-1 sm:max-w-sm">
      <SearchIcon className="pointer-events-none absolute left-3.5 top-1/2 h-[18px] w-[18px] -translate-y-1/2 text-content-faint" />
      <input
        type="search"
        value={value}
        onChange={(event) => onChange(event.target.value)}
        placeholder="Buscar partida…"
        aria-label="Buscar partida por código o nombre"
        className="h-11 w-full rounded-full border border-line/15 bg-elevated pl-11 pr-4 text-base text-content-strong shadow-sm outline-none transition placeholder:text-content-faint focus-visible:border-accent focus-visible:ring-2 focus-visible:ring-accent/30 md:text-sm"
      />
    </div>
  );
}
