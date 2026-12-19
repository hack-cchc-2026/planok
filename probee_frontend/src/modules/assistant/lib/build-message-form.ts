export const ACCEPTED_FILE_TYPES = ".jpg,.jpeg,.png,.webp,.gif,.pdf,.dwg,.dxf";
export const MAX_ATTACHMENTS = 5;
export const MAX_MESSAGE_LENGTH = 4000;

export function buildMessageForm(text: string, files: File[], conversationId: string | null): FormData {
  const form = new FormData();
  form.set("text", text.trim());
  if (conversationId)
    form.set("conversationId", conversationId);
  for (const file of files.slice(0, MAX_ATTACHMENTS))
    form.append("files", file, file.name);
  return form;
}

export function canSendMessage(text: string, files: File[], isSending: boolean): boolean {
  return !isSending && (text.trim().length > 0 || files.length > 0) && text.length <= MAX_MESSAGE_LENGTH;
}
