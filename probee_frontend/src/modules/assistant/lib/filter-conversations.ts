import type { AssistantConversationSummary } from "@/types";

function normalize(text: string): string {
  return text.normalize("NFD").replace(/[\u0300-\u036F]/g, "").toLowerCase();
}

export function filterConversations(
  conversations: AssistantConversationSummary[],
  query: string,
): AssistantConversationSummary[] {
  const normalizedQuery = normalize(query.trim());

  if (!normalizedQuery)
    return conversations;

  return conversations.filter((conversation) =>
    normalize(conversation.title).includes(normalizedQuery),
  );
}
