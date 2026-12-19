"use client";

import { CornerDownLeft, Map, Search } from "lucide-react";
import { useRouter } from "next/navigation";
import { useEffect, useId, useMemo, useRef, useState } from "react";
import { createPortal } from "react-dom";

import { cn } from "@/shared/lib/utils";

import { searchCommands, type Command } from "./search-commands";

interface CommandPaletteProps {
  isOpen: boolean;
  commands: Command[];
  onClose: () => void;
}

export function CommandPalette({ isOpen, commands, onClose }: CommandPaletteProps) {
  const router = useRouter();
  const [query, setQuery] = useState("");
  const [highlightedIndex, setHighlightedIndex] = useState(0);
  const [isMounted, setIsMounted] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);
  const listId = useId();

  const results = useMemo(() => searchCommands(commands, query), [commands, query]);

  useEffect(() => setIsMounted(true), []);

  useEffect(() => {
    if (!isOpen)
      return;

    setQuery("");
    setHighlightedIndex(0);
    inputRef.current?.focus();
  }, [isOpen]);

  if (!isOpen || !isMounted)
    return null;

  function runCommand(command: Command | undefined) {
    if (!command)
      return;

    onClose();
    router.push(command.href);
  }

  function handleKeyDown(event: React.KeyboardEvent<HTMLInputElement>) {
    if (event.key === "ArrowDown") {
      event.preventDefault();
      setHighlightedIndex((current) => Math.min(current + 1, results.length - 1));
    } else if (event.key === "ArrowUp") {
      event.preventDefault();
      setHighlightedIndex((current) => Math.max(current - 1, 0));
    } else if (event.key === "Enter") {
      event.preventDefault();
      runCommand(results[highlightedIndex]);
    } else if (event.key === "Escape") {
      onClose();
    }
  }

  return createPortal(
    <div className="dark fixed inset-0 z-50 flex items-start justify-center p-4 pt-[12vh]" role="presentation">
      <button
        type="button"
        aria-label="Cerrar la búsqueda"
        tabIndex={-1}
        onClick={onClose}
        className="absolute inset-0 bg-space-950/60 backdrop-blur-sm"
      />

      <div
        role="dialog"
        aria-modal="true"
        aria-label="Buscar"
        className="relative w-full max-w-xl overflow-hidden rounded-2xl border border-line/10 bg-elevated text-content shadow-menu motion-safe:animate-rise-in"
      >
        <div className="flex items-center gap-3 border-b border-line/10 px-4">
          <Search className="h-5 w-5 shrink-0 text-content-muted" aria-hidden />

          <input
            ref={inputRef}
            value={query}
            onChange={(event) => {
              setQuery(event.target.value);
              setHighlightedIndex(0);
            }}
            onKeyDown={handleKeyDown}
            role="combobox"
            aria-expanded="true"
            aria-controls={listId}
            aria-activedescendant={results[highlightedIndex] ? `${listId}-${highlightedIndex}` : undefined}
            placeholder="Busca una página o una partida"
            className="min-h-14 w-full bg-transparent text-base text-content-strong outline-none placeholder:text-content-faint"
          />

          <kbd className="hidden rounded-md border border-line/10 bg-hover/[0.05] px-1.5 py-0.5 text-[0.625rem] font-medium text-content-faint sm:block">
            Esc
          </kbd>
        </div>

        <ul id={listId} role="listbox" className="max-h-[50vh] overflow-y-auto p-2">
          {results.length === 0 && (
            <li className="px-3 py-8 text-center text-sm text-content-muted">
              No encontramos resultados para esa búsqueda.
            </li>
          )}

          {results.map((command, index) => (
            <li
              key={command.id}
              id={`${listId}-${index}`}
              role="option"
              aria-selected={index === highlightedIndex}
              onMouseEnter={() => setHighlightedIndex(index)}
              onClick={() => runCommand(command)}
              className={cn(
                "flex min-h-12 cursor-pointer items-center gap-3 rounded-xl px-3 text-sm",
                index === highlightedIndex ? "bg-accent/15 text-content-strong" : "text-content",
              )}
            >
              <Map className="h-4 w-4 shrink-0 text-content-muted" aria-hidden />

              <span className="flex min-w-0 flex-1 flex-col">
                <span className="truncate font-medium">{command.label}</span>
                <span className="truncate text-xs text-content-muted">{`${command.group} · ${command.hint}`}</span>
              </span>

              {index === highlightedIndex && (
                <CornerDownLeft className="h-4 w-4 shrink-0 text-content-faint" aria-hidden />
              )}
            </li>
          ))}
        </ul>
      </div>
    </div>,
    document.body,
  );
}
