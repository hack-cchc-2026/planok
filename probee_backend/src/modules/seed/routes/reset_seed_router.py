from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.modules.seed.repositories.replace_seed_data_repository import (
    ReplaceSeedDataRepository,
)
from src.modules.seed.services.load_seed_service import LoadSeedService
from src.modules.seed.services.reset_seed_service import ResetSeedService

router = APIRouter(tags=["seed"])


@router.post("/seed/reset", status_code=status.HTTP_204_NO_CONTENT)
async def reset_seed(session: AsyncSession = Depends(get_session)) -> None:
    reset_seed_service = ResetSeedService(
        LoadSeedService(ReplaceSeedDataRepository(session))
    )

    await reset_seed_service.execute()
