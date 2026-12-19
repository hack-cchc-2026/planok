from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.capture.models.capture_request_model import CaptureRequest


class CaptureRequestRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def save(self, capture: CaptureRequest) -> CaptureRequest:
        self.session.add(capture)
        await self.session.commit()
        return capture

    async def find_by_token_hash(self, token_hash: str) -> CaptureRequest | None:
        result = await self.session.execute(select(CaptureRequest).where(CaptureRequest.token_hash == token_hash))
        return result.scalar_one_or_none()

    async def find(self, tenant_id: str, user_id: str, capture_id: str) -> CaptureRequest | None:
        result = await self.session.execute(
            select(CaptureRequest).where(
                CaptureRequest.tenant_id == tenant_id,
                CaptureRequest.user_id == user_id,
                CaptureRequest.id == capture_id,
            )
        )
        return result.scalar_one_or_none()

    async def claim(self, capture_id: str, now) -> bool:
        """Marca el enlace como usado solo si nadie lo usó antes (evita dos envíos simultáneos)."""
        result = await self.session.execute(
            update(CaptureRequest)
            .where(CaptureRequest.id == capture_id, CaptureRequest.used_at.is_(None))
            .values(used_at=now)
        )
        await self.session.commit()
        return result.rowcount == 1

    async def release(self, capture_id: str) -> None:
        await self.session.execute(update(CaptureRequest).where(CaptureRequest.id == capture_id).values(used_at=None))
        await self.session.commit()

    async def set_evidence(self, capture_id: str, evidence_id: str) -> None:
        await self.session.execute(update(CaptureRequest).where(CaptureRequest.id == capture_id).values(evidence_id=evidence_id))
        await self.session.commit()
