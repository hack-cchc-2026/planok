"""Importa todos los modelos para que SQLAlchemy y Alembic conozcan cada tabla."""

from src.modules.evidence.models.evidence_model import Evidence  # noqa: F401
from src.modules.evidence.models.evidence_media_model import EvidenceMedia  # noqa: F401
from src.modules.evidence.models.evidence_photo_model import EvidencePhoto  # noqa: F401
from src.modules.criteria.models.criteria_proposal_model import CriteriaProposal  # noqa: F401
from src.modules.payment.models.payment_statement_line_model import PaymentStatementLine  # noqa: F401
from src.modules.payment.models.payment_statement_model import PaymentStatement  # noqa: F401
from src.modules.platform_admin.models.platform_admin_model import PlatformAdmin  # noqa: F401
from src.modules.project.models.budget_chapter_model import BudgetChapter  # noqa: F401
from src.modules.project.models.budget_item_model import BudgetItem  # noqa: F401
from src.modules.project.models.project_document_model import ProjectDocument  # noqa: F401
from src.modules.project.models.project_model import Project  # noqa: F401
from src.modules.project.models.work_item_model import WorkItem  # noqa: F401
from src.modules.project.models.plan_sheet_model import PlanSheet  # noqa: F401
from src.modules.project.models.sheet_layer_model import SheetLayer  # noqa: F401
from src.modules.project.models.zone_model import Zone  # noqa: F401
from src.modules.tenant.models.tenant_model import Tenant  # noqa: F401
from src.modules.tenant_user.models.project_permission_model import ProjectPermission  # noqa: F401
from src.modules.tenant_user.models.tenant_user_model import TenantUser  # noqa: F401
from src.modules.tenant_user.models.tenant_user_permission_model import (  # noqa: F401
    TenantUserPermission,
)
from src.modules.activity.models.activity_log_model import ActivityLog  # noqa: F401
from src.modules.assistant.models.assistant_conversation_model import (  # noqa: F401
    AssistantConversation,
)
from src.modules.assistant.models.assistant_message_model import AssistantMessage  # noqa: F401
from src.modules.oauth.models.oauth_authorization_code_model import (  # noqa: F401
    OAuthAuthorizationCode,
)
from src.modules.oauth.models.oauth_client_model import OAuthClient  # noqa: F401
from src.modules.oauth.models.oauth_refresh_token_model import OAuthRefreshToken  # noqa: F401
from src.modules.stored_file.models.stored_file_model import StoredFile  # noqa: F401
from src.modules.capture.models.capture_request_model import CaptureRequest  # noqa: F401
