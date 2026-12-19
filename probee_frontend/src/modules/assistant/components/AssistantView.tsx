"use client";

import { Bot, Paperclip, Send, X } from "lucide-react";
import { useCallback, useEffect, useRef, useState, type FormEvent, type KeyboardEvent } from "react";
import { ApiError, UNEXPECTED_ERROR_MESSAGE, useApi } from "@/shared/lib/api";
import { useAsyncData } from "@/shared/lib/hooks";
import { SecondarySidebarPortal } from "@/shared/lib/layout";
import { cn } from "@/shared/lib/utils";
import { Button, Card, EmptyState, ErrorState, Modal, PageSkeleton } from "@/shared/ui";
import { SidebarToggleIcon } from "@/shared/ui/icons";
import type {
  AssistantConversation,
  AssistantConversationSummary,
  AssistantStatus,
} from "@/types";
import {
  ACCEPTED_FILE_TYPES,
  buildMessageForm,
  canSendMessage,
  MAX_ATTACHMENTS,
  MAX_MESSAGE_LENGTH,
} from "../lib/build-message-form";
import { ConversationsSidebar } from "./ConversationsSidebar";
import { MessageBubble, ThinkingBubble } from "./MessageBubble";

const SUGGESTIONS = [
  "¿Cómo va el avance de la obra?",
  "¿Qué partidas están atrasadas?",
  "¿Qué evidencias están pendientes de revisión?",
];

export function AssistantView() {
  const api = useApi();
  const [conversation, setConversation] = useState<AssistantConversation | null>(null);
  const [conversations, setConversations] = useState<AssistantConversationSummary[]>([]);
  const [text, setText] = useState("");
  const [files, setFiles] = useState<File[]>([]);
  const [isSending, setIsSending] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [isSidebarHidden, setIsSidebarHidden] = useState(false);
  const [isHistoryOpen, setIsHistoryOpen] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const endRef = useRef<HTMLDivElement>(null);

  const load = useCallback(async () => {
    const [status, list] = await Promise.all([
      api<AssistantStatus>("/assistant/status"),
      api<AssistantConversationSummary[]>("/assistant/conversations"),
    ]);
    return { status, list };
  }, [api]);
  const { data, error: loadError, isLoading, reload } = useAsyncData(load);

  useEffect(() => {
    if (data)
      setConversations(data.list);
  }, [data]);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth", block: "end" });
  }, [conversation, isSending]);

  async function openConversation(conversationId: string) {
    setError(null);
    try {
      setConversation(await api<AssistantConversation>(`/assistant/conversations/${encodeURIComponent(conversationId)}`));
    } catch (caughtError) {
      setError(caughtError instanceof ApiError ? caughtError.message : UNEXPECTED_ERROR_MESSAGE);
    }
  }

  async function send(messageText: string) {
    if (!canSendMessage(messageText, files, isSending))
      return;
    setIsSending(true);
    setError(null);
    try {
      const updated = await api<AssistantConversation>("/assistant/messages", {
        method: "POST",
        body: buildMessageForm(messageText, files, conversation?.id ?? null),
      });
      setConversation(updated);
      setText("");
      setFiles([]);
      setConversations((current) => [updated, ...current.filter((item) => item.id !== updated.id)]);
    } catch (caughtError) {
      setError(caughtError instanceof ApiError ? caughtError.message : UNEXPECTED_ERROR_MESSAGE);
    } finally {
      setIsSending(false);
    }
  }

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    void send(text);
  }

  function handleKeyDown(event: KeyboardEvent<HTMLTextAreaElement>) {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      void send(text);
    }
  }

  if (isLoading && !data)
    return <PageSkeleton />;
  if (loadError)
    return <ErrorState message={loadError} onRetry={reload} />;
  if (!data)
    return null;

  function handleSelectConversation(conversationId: string) {
    setIsHistoryOpen(false);
    void openConversation(conversationId);
  }

  function handleNewConversation() {
    setIsHistoryOpen(false);
    setConversation(null);
  }

  const sidebarProps = {
    conversations,
    selectedConversationId: conversation?.id ?? null,
    onSelect: handleSelectConversation,
    onNew: handleNewConversation,
  };

  return (
    <div className="flex min-h-0 flex-1 flex-col gap-4 px-4 py-4 md:px-6">
      {!isSidebarHidden && (
        <SecondarySidebarPortal>
          <ConversationsSidebar {...sidebarProps} onCollapse={() => setIsSidebarHidden(true)} />
        </SecondarySidebarPortal>
      )}
      <Modal isOpen={isHistoryOpen} title="Conversaciones" onClose={() => setIsHistoryOpen(false)}>
        <ConversationsSidebar {...sidebarProps} isEmbedded onCollapse={() => setIsHistoryOpen(false)} />
      </Modal>
      <div className={cn("items-center gap-2", isSidebarHidden ? "flex" : "flex md:hidden")}>
        <button
          type="button"
          onClick={() => setIsHistoryOpen(true)}
          aria-label="Abrir el panel de conversaciones"
          className="flex h-11 w-11 shrink-0 items-center justify-center rounded-full border border-line/15 bg-elevated text-content-muted shadow-sm outline-none transition-colors duration-150 hover:border-line/25 hover:text-content-strong focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent md:hidden"
        >
          <SidebarToggleIcon className="h-[18px] w-[18px]" />
        </button>
        {isSidebarHidden && (
          <button
            type="button"
            onClick={() => setIsSidebarHidden(false)}
            aria-label="Mostrar el panel de conversaciones"
            className="hidden h-11 w-11 shrink-0 items-center justify-center rounded-full border border-line/15 bg-elevated text-content-muted shadow-sm outline-none transition-colors duration-150 hover:border-line/25 hover:text-content-strong focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent md:flex"
          >
            <SidebarToggleIcon className="h-[18px] w-[18px]" />
          </button>
        )}
      </div>
      {!data.status.isAvailable && (
        <p role="status" className="rounded-xl border border-amber-300 bg-amber-50 px-4 py-3 text-base text-amber-900 md:text-sm">
          El asistente no está configurado en este servidor. Puedes escribir, pero no recibirás respuestas del modelo.
        </p>
      )}
      <div className="flex min-h-[60vh] flex-1 flex-col">
        <Card className="flex min-h-0 flex-1 flex-col">
          <div className="min-h-0 flex-1 overflow-y-auto p-4">
            {!conversation && !isSending
              ? (
                  <div className="flex flex-col items-center gap-4">
                    <EmptyState icon={Bot} title="¿En qué te ayudo?" message="Puedes adjuntar fotos, PDF o planos DWG y DXF." />
                    <div className="flex flex-wrap justify-center gap-2">
                      {SUGGESTIONS.map((suggestion) => (
                        <Button key={suggestion} variant="secondary" size="sm" onClick={() => void send(suggestion)}>
                          {suggestion}
                        </Button>
                      ))}
                    </div>
                  </div>
                )
              : (
                  <ol className="flex flex-col gap-4" aria-live="polite">
                    {conversation?.messages.map((message) => <MessageBubble key={message.id} message={message} />)}
                    {isSending && <ThinkingBubble />}
                  </ol>
                )}
            <div ref={endRef} />
          </div>
          <form onSubmit={handleSubmit} className="flex flex-col gap-2 border-t border-line/[0.08] p-3">
            {error && <p role="alert" className="text-sm text-red-700">{error}</p>}
            {files.length > 0 && (
              <ul className="flex flex-wrap gap-2">
                {files.map((file, index) => (
                  <li key={`${file.name}-${index}`} className="inline-flex items-center gap-1.5 rounded-full bg-canvas px-3 py-1 text-xs text-content-strong">
                    {file.name}
                    <button type="button" aria-label={`Quitar ${file.name}`} onClick={() => setFiles((current) => current.filter((_, position) => position !== index))}>
                      <X className="h-3.5 w-3.5" aria-hidden />
                    </button>
                  </li>
                ))}
              </ul>
            )}
            <div className="flex items-end gap-2">
              <input
                ref={fileInputRef}
                type="file"
                multiple
                accept={ACCEPTED_FILE_TYPES}
                className="sr-only"
                aria-label="Adjuntar archivos"
                onChange={(event) => {
                  const selected = Array.from(event.target.files ?? []);
                  setFiles((current) => [...current, ...selected].slice(0, MAX_ATTACHMENTS));
                  event.target.value = "";
                }}
              />
              <Button type="button" variant="ghost" size="icon" aria-label="Adjuntar archivo" onClick={() => fileInputRef.current?.click()}>
                <Paperclip className="h-5 w-5" aria-hidden />
              </Button>
              <label htmlFor="assistant-text" className="sr-only">Mensaje</label>
              <textarea
                id="assistant-text"
                rows={2}
                value={text}
                maxLength={MAX_MESSAGE_LENGTH}
                onChange={(event) => setText(event.target.value)}
                onKeyDown={handleKeyDown}
                placeholder="Escribe tu mensaje"
                className="min-h-12 flex-1 resize-none rounded-xl border border-line/20 bg-surface px-3.5 py-2.5 text-base text-content-strong placeholder:text-content-faint md:text-sm"
              />
              <Button type="submit" size="icon" aria-label="Enviar" disabled={!canSendMessage(text, files, isSending)}>
                <Send className="h-5 w-5" aria-hidden />
              </Button>
            </div>
          </form>
        </Card>
      </div>
    </div>
  );
}
