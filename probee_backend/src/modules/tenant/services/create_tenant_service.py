from datetime import datetime
from uuid import uuid4

from src.core.exceptions.conflict_exception import ConflictException
from src.modules.seed.services.load_seed_service import LoadSeedService
from src.modules.tenant.models.tenant_model import Tenant
from src.modules.tenant.repositories.find_tenant_by_slug_repository import (
    FindTenantBySlugRepository,
)
from src.modules.tenant.repositories.save_tenant_repository import SaveTenantRepository
from src.shared.helpers.tenant.build_tenant_schema_helper import build_tenant_schema
from src.shared.schemas.tenant_schemas import CreateTenantRequestSchema, TenantSchema


class CreateTenantService:
    def __init__(
        self,
        find_tenant_by_slug_repository: FindTenantBySlugRepository,
        save_tenant_repository: SaveTenantRepository,
        load_seed_service: LoadSeedService,
    ):
        self.find_tenant_by_slug_repository = find_tenant_by_slug_repository
        self.save_tenant_repository = save_tenant_repository
        self.load_seed_service = load_seed_service

    async def execute(self, request: CreateTenantRequestSchema, now: datetime) -> TenantSchema:
        existing = await self.find_tenant_by_slug_repository.execute(request.slug)
        if existing is not None:
            raise ConflictException("Ya existe una organización con ese identificador", "slug")

        tenant = await self.save_tenant_repository.execute(
            Tenant(
                id=str(uuid4()),
                slug=request.slug,
                name=request.name,
                is_active=True,
                enabled_modules=list(request.enabled_modules),
                created_at=now,
                assistant_instructions="",
                llm_provider="platform",
                llm_model="",
                llm_region="",
                llm_base_url="",
                llm_api_key_encrypted="",
                llm_api_key_hint="",
            )
        )

        if request.load_demo_data:
            await self.load_seed_service.execute(tenant.id)

        return build_tenant_schema(tenant)
