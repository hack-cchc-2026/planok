"use client";

import { Paperclip, Send, X } from "lucide-react";
import { useRef, type FormEvent, type KeyboardEvent } from "react";

import { cn } from "@/shared/lib/utils";

import { ACCEPTED_FILE_TYPES, MAX_ATTACHMENTS, MAX_MESSAGE_LENGTH } from "../lib/build-message-form";

interface AssistantComposerProps {
  text: string;
  files: File[];
  error: string | null;
  canSend: boolean;
  onTextChange: (text: string) => void;
  onFilesChange: (files: File[]) => void;
  onSubmit: () => void;
}

export function AssistantComposer({
  text,
  files,
  error,
  canSend,
  onTextChange,
  onFilesChange,
  onSubmit,
}: AssistantComposerProps) {
  const fileInputRef = useRef<HTMLInputElement>(null);

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    onSubmit();
  }

  function handleKeyDown(event: KeyboardEvent<HTMLTextAreaElement>) {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      onSubmit();
    }
  }

  return (
    <form
      onSubmit={handleSubmit}
      className="flex flex-col gap-2 rounded-2xl border border-line/15 bg-surface px-4 pb-3 pt-3.5 shadow-[0_8px_24px_-12px_rgb(15_23_42/0.18)] focus-within:border-line/25"
    >
      {error && (
        <p role="alert" className="text-base text-red-700 md:text-sm">
          {error}
        </p>
      )}
      {files.length > 0 && (
        <ul className="flex flex-wrap gap-2">
          {files.map((file, index) => (
            <li
              key={`${file.name}-${index}`}
              className="inline-flex max-w-full items-center gap-1 rounded-full bg-canvas py-1 pl-3 pr-1 text-sm text-content-strong"
            >
              <span className="truncate">{file.name}</span>
              <button
                type="button"
                aria-label={`Quitar ${file.name}`}
                onClick={() => onFilesChange(files.filter((_, position) => position !== index))}
                className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full text-content-muted hover:bg-hover/[0.06] hover:text-content-strong focus-visible:outline-2 focus-visible:outline-accent"
              >
                <X className="h-4 w-4" aria-hidden />
              </button>
            </li>
          ))}
        </ul>
      )}
      <label htmlFor="assistant-text" className="sr-only">
        Mensaje
      </label>
      <textarea
        id="assistant-text"
        rows={1}
        value={text}
        maxLength={MAX_MESSAGE_LENGTH}
        onChange={(event) => onTextChange(event.target.value)}
        onKeyDown={handleKeyDown}
        placeholder="Escribe tu mensaje"
        className="max-h-48 min-h-[2.75rem] w-full resize-none bg-transparent px-1 py-1.5 text-base text-content-strong outline-none placeholder:text-content-faint [field-sizing:content]"
      />
      <div className="flex items-center justify-between gap-3">
        <input
          ref={fileInputRef}
          type="file"
          multiple
          accept={ACCEPTED_FILE_TYPES}
          className="sr-only"
          tabIndex={-1}
          aria-hidden
          onChange={(event) => {
            const selected = Array.from(event.target.files ?? []);

            onFilesChange([...files, ...selected].slice(0, MAX_ATTACHMENTS));
            event.target.value = "";
          }}
        />
        <button
          type="button"
          onClick={() => fileInputRef.current?.click()}
          disabled={files.length >= MAX_ATTACHMENTS}
          className="-ml-1 inline-flex min-h-11 items-center gap-2 rounded-xl px-2 text-base font-medium text-content-muted outline-none transition-colors hover:bg-hover/[0.05] hover:text-content-strong focus-visible:outline-2 focus-visible:outline-accent disabled:cursor-not-allowed disabled:opacity-50 md:text-sm"
        >
          <Paperclip className="h-5 w-5" aria-hidden />
          Recursos
        </button>
        <button
          type="submit"
          aria-label="Enviar"
          disabled={!canSend}
          className={cn(
            "flex h-12 w-12 shrink-0 items-center justify-center rounded-full outline-none transition-colors focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent",
            canSend
              ? "bg-brand-600 text-white hover:bg-brand-700"
              : "cursor-not-allowed bg-slate-100 text-content-muted",
          )}
        >
          <Send className="h-5 w-5" aria-hidden />
        </button>
      </div>
    </form>
  );
}
