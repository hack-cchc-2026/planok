from fastapi import APIRouter

from src.modules.dashboard.routes.get_dashboard_router import (
    router as get_dashboard_router,
)
from src.modules.evidence.routes.create_evidence_router import (
    router as create_evidence_router,
)
from src.modules.evidence.routes.list_evidences_router import (
    router as list_evidences_router,
)
from src.modules.evidence.routes.read_photo_router import router as read_photo_router
from src.modules.evidence.routes.review_evidence_router import (
    router as review_evidence_router,
)
from src.modules.health.routes.check_health_router import router as health_router
from src.modules.project.routes.get_project_overview_router import (
    router as get_project_overview_router,
)
from src.modules.report.routes.get_report_router import router as get_report_router
from src.modules.seed.routes.reset_seed_router import router as reset_seed_router

api_router = APIRouter()

api_router.include_router(health_router)
api_router.include_router(get_project_overview_router)
api_router.include_router(list_evidences_router)
api_router.include_router(create_evidence_router)
api_router.include_router(read_photo_router)
api_router.include_router(review_evidence_router)
api_router.include_router(get_dashboard_router)
api_router.include_router(get_report_router)
api_router.include_router(reset_seed_router)
