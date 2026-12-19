"use client";

import { Bot, MessageSquarePlus, Paperclip, Send, X } from "lucide-react";
import { useCallback, useEffect, useRef, useState, type FormEvent, type KeyboardEvent } from "react";
import { ApiError, UNEXPECTED_ERROR_MESSAGE, useApi } from "@/shared/lib/api";
import { useAsyncData } from "@/shared/lib/hooks";
import { cn } from "@/shared/lib/utils";
import { Button, Card, EmptyState, ErrorState, PageHeader, PageSkeleton } from "@/shared/ui";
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

  return (
    <div className="flex min-h-0 flex-1 flex-col gap-4 p-4 md:p-8">
      <PageHeader
        title="Asistente"
        description={data.status.canWrite
          ? "Pregunta por la obra o pide registrar y revisar. Te pedirá confirmación antes de cambiar datos."
          : "Pregunta por la obra. Con tus permisos el asistente solo consulta."}
        action={(
          <Button variant="secondary" size="sm" onClick={() => setConversation(null)}>
            <MessageSquarePlus className="h-4 w-4" aria-hidden />
            Nueva conversación
          </Button>
        )}
      />
      {!data.status.isAvailable && (
        <p role="status" className="rounded-xl border border-amber-300 bg-amber-50 px-4 py-3 text-sm text-amber-900">
          El asistente no está configurado en este servidor. Puedes escribir, pero no recibirás respuestas del modelo.
        </p>
      )}
      <div className="grid min-h-[60vh] flex-1 gap-4 md:grid-cols-[240px_1fr]">
        <Card className="hidden flex-col gap-1 overflow-y-auto p-2 md:flex">
          <p className="px-2 py-1.5 text-xs font-semibold uppercase tracking-wide text-content-muted">Conversaciones</p>
          {conversations.length === 0 && <p className="px-2 text-sm text-content-muted">Aún no tienes conversaciones.</p>}
          {conversations.map((item) => (
            <button
              key={item.id}
              type="button"
              onClick={() => void openConversation(item.id)}
              className={cn(
                "truncate rounded-lg px-2.5 py-2 text-left text-sm hover:bg-hover/[0.05]",
                conversation?.id === item.id ? "bg-brand-50 font-medium text-brand-800" : "text-content",
              )}
            >
              {item.title}
            </button>
          ))}
        </Card>
        <Card className="flex min-h-0 flex-col">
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
