from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.assistant.models.assistant_conversation_model import AssistantConversation
from src.modules.assistant.models.assistant_message_model import AssistantMessage


class AssistantConversationRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def find(self, tenant_id: str, user_id: str, conversation_id: str) -> AssistantConversation | None:
        result = await self.session.execute(
            select(AssistantConversation).where(
                AssistantConversation.id == conversation_id,
                AssistantConversation.tenant_id == tenant_id,
                AssistantConversation.user_id == user_id,
            )
        )
        return result.scalar_one_or_none()

    async def list_for_user(self, tenant_id: str, user_id: str) -> list[AssistantConversation]:
        result = await self.session.execute(
            select(AssistantConversation)
            .where(AssistantConversation.tenant_id == tenant_id, AssistantConversation.user_id == user_id)
            .order_by(AssistantConversation.updated_at.desc())
            .limit(50)
        )
        return list(result.scalars().all())

    async def save(self, conversation: AssistantConversation) -> AssistantConversation:
        self.session.add(conversation)
        await self.session.commit()
        await self.session.refresh(conversation, attribute_names=["messages"])
        return conversation

    async def add_message(self, conversation: AssistantConversation, message: AssistantMessage) -> AssistantMessage:
        conversation.messages.append(message)
        conversation.updated_at = message.created_at
        await self.session.commit()
        return message

    async def delete(self, conversation: AssistantConversation) -> None:
        await self.session.delete(conversation)
        await self.session.commit()
