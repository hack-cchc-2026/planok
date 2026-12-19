import { describe, expect, it } from "vitest";

import type { AssistantConversationSummary } from "@/types";

import { filterConversations } from "./filter-conversations";

const CONVERSATIONS = [
  { id: "1", title: "Avance de la obra" },
  { id: "2", title: "Partidas atrasadas" },
] as AssistantConversationSummary[];

describe("filterConversations", () => {
  it("returns every conversation without a query", () => {
    expect(filterConversations(CONVERSATIONS, "  ")).toHaveLength(2);
  });

  it("matches ignoring accents and case", () => {
    const result = filterConversations(CONVERSATIONS, "ATRASÁDAS");

    expect(result.map((conversation) => conversation.id)).toEqual(["2"]);
  });
});
