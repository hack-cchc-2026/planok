import { buildMessageForm, canSendMessage } from "./build-message-form";

describe("buildMessageForm", () => {
  it("includes text, conversation and files", () => {
    const file = new File(["x"], "plano.dxf");
    const form = buildMessageForm("  hola ", [file], "c1");

    expect(form.get("text")).toBe("hola");
    expect(form.get("conversationId")).toBe("c1");
    expect((form.getAll("files")[0] as File).name).toBe("plano.dxf");
  });

  it("omits the conversation for a new chat", () => {
    expect(buildMessageForm("hola", [], null).has("conversationId")).toBe(false);
  });
});

describe("canSendMessage", () => {
  it("needs text or a file and not be sending", () => {
    expect(canSendMessage("", [], false)).toBe(false);
    expect(canSendMessage("hola", [], true)).toBe(false);
    expect(canSendMessage("", [new File(["x"], "a.png")], false)).toBe(true);
  });
});
