from fastapi import APIRouter

from src.modules.tenant.routes.tenant_llm_settings_router import router as tenant_llm_settings_router
from src.modules.assistant.routes.assistant_router import router as assistant_router
from src.modules.tenant.routes.get_platform_integrations_router import (
    router as get_platform_integrations_router,
)
from src.modules.mcp.routes.mcp_connections_router import router as mcp_connections_router
from src.modules.mcp.routes.mcp_router import router as mcp_router
from src.modules.oauth.routes.oauth_router import router as oauth_router
from src.modules.stored_file.routes.download_file_router import router as download_file_router
from src.modules.stored_file.routes.list_documents_router import router as list_documents_router
from src.modules.stored_file.routes.upload_document_router import router as upload_document_router
from src.modules.activity.routes.list_activity_router import router as list_activity_router
from src.modules.activity.routes.platform_list_activity_router import (
    router as platform_list_activity_router,
)
from src.modules.auth.routes.get_me_router import router as get_me_router
from src.modules.auth.routes.login_router import router as login_router
from src.modules.dashboard.routes.get_dashboard_router import (
    router as get_dashboard_router,
)
from src.modules.capture.routes.capture_router import router as capture_router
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
from src.modules.platform_admin.routes.create_platform_admin_router import (
    router as create_platform_admin_router,
)
from src.modules.platform_admin.routes.get_platform_me_router import (
    router as get_platform_me_router,
)
from src.modules.platform_admin.routes.list_platform_admins_router import (
    router as list_platform_admins_router,
)
from src.modules.platform_admin.routes.platform_login_router import (
    router as platform_login_router,
)
from src.modules.platform_admin.routes.update_platform_admin_router import (
    router as update_platform_admin_router,
)
from src.modules.project.routes.create_project_router import router as create_project_router
from src.modules.project.routes.get_project_overview_router import (
    router as get_project_overview_router,
)
from src.modules.project.routes.list_projects_router import router as list_projects_router
from src.modules.project.routes.update_project_router import router as update_project_router
from src.modules.plan_sheet.routes.list_plan_sheets_router import router as list_plan_sheets_router
from src.modules.plan_sheet.routes.create_plan_sheet_router import router as create_plan_sheet_router
from src.modules.plan_sheet.routes.update_plan_sheet_router import router as update_plan_sheet_router
from src.modules.plan_sheet.routes.delete_plan_entity_router import router as delete_plan_entity_router
from src.modules.plan_sheet.routes.add_sheet_layer_router import router as add_sheet_layer_router
from src.modules.plan_sheet.routes.replace_sheet_zones_router import router as replace_sheet_zones_router
from src.modules.plan_sheet.routes.assign_work_item_zone_router import router as assign_work_item_zone_router
from src.modules.project_import.routes.apply_import_router import router as apply_import_router
from src.modules.project_import.routes.arrange_plan_router import router as arrange_plan_router
from src.modules.project_import.routes.get_import_proposal_router import router as get_import_proposal_router
from src.modules.project_import.routes.list_project_documents_router import router as list_project_documents_router
from src.modules.project_import.routes.upload_project_documents_router import (
    router as upload_project_documents_router,
)
from src.modules.payment.routes.list_payment_statements_router import router as list_payment_statements_router
from src.modules.criteria.routes.generate_criteria_proposals_router import router as generate_criteria_proposals_router
from src.modules.criteria.routes.generate_quality_criteria_router import router as generate_quality_criteria_router
from src.modules.criteria.routes.list_criteria_proposals_router import router as list_criteria_proposals_router
from src.modules.criteria.routes.review_criteria_proposals_router import router as review_criteria_proposals_router
from src.modules.payment.routes.prepare_payment_statement_router import router as prepare_payment_statement_router
from src.modules.payment.routes.review_payment_statement_router import router as review_payment_statement_router
from src.modules.report.routes.get_report_router import router as get_report_router
from src.modules.seed.routes.reset_seed_router import router as reset_seed_router
from src.modules.tenant.routes.create_tenant_router import router as create_tenant_router
from src.modules.tenant.routes.get_tenant_router import router as get_tenant_router
from src.modules.tenant.routes.list_module_catalog_router import (
    router as list_module_catalog_router,
)
from src.modules.tenant.routes.list_tenants_router import router as list_tenants_router
from src.modules.tenant.routes.load_tenant_demo_data_router import (
    router as load_tenant_demo_data_router,
)
from src.modules.tenant.routes.update_tenant_router import router as update_tenant_router
from src.modules.tenant_user.routes.create_user_router import router as create_user_router
from src.modules.tenant_user.routes.list_tenant_modules_router import (
    router as list_tenant_modules_router,
)
from src.modules.tenant_user.routes.list_users_router import router as list_users_router
from src.modules.tenant_user.routes.platform_create_tenant_user_router import (
    router as platform_create_tenant_user_router,
)
from src.modules.tenant_user.routes.platform_list_tenant_users_router import (
    router as platform_list_tenant_users_router,
)
from src.modules.tenant_user.routes.platform_replace_tenant_user_permissions_router import (
    router as platform_replace_tenant_user_permissions_router,
)
from src.modules.tenant_user.routes.platform_update_tenant_user_router import (
    router as platform_update_tenant_user_router,
)
from src.modules.tenant_user.routes.replace_user_permissions_router import (
    router as replace_user_permissions_router,
)
from src.modules.tenant_user.routes.project_members_router import router as project_members_router
from src.modules.project.routes.platform_list_tenant_projects_router import (
    router as platform_list_tenant_projects_router,
)
from src.modules.tenant_user.routes.update_user_router import router as update_user_router

api_router = APIRouter()

api_router.include_router(health_router)

# Organización (usuarios de una tenencia)
api_router.include_router(login_router)
api_router.include_router(get_me_router)
api_router.include_router(list_tenant_modules_router)
api_router.include_router(list_projects_router)
api_router.include_router(create_project_router)
api_router.include_router(get_project_overview_router)
api_router.include_router(update_project_router)
api_router.include_router(upload_project_documents_router)
api_router.include_router(get_import_proposal_router)
api_router.include_router(apply_import_router)
api_router.include_router(arrange_plan_router)
api_router.include_router(list_project_documents_router)
api_router.include_router(list_plan_sheets_router)
api_router.include_router(create_plan_sheet_router)
api_router.include_router(update_plan_sheet_router)
api_router.include_router(delete_plan_entity_router)
api_router.include_router(add_sheet_layer_router)
api_router.include_router(replace_sheet_zones_router)
api_router.include_router(assign_work_item_zone_router)
api_router.include_router(list_evidences_router)
api_router.include_router(create_evidence_router)
api_router.include_router(capture_router)
api_router.include_router(read_photo_router)
api_router.include_router(review_evidence_router)
api_router.include_router(get_dashboard_router)
api_router.include_router(get_report_router)
api_router.include_router(list_payment_statements_router)
api_router.include_router(generate_criteria_proposals_router)
api_router.include_router(generate_quality_criteria_router)
api_router.include_router(list_criteria_proposals_router)
api_router.include_router(review_criteria_proposals_router)
api_router.include_router(prepare_payment_statement_router)
api_router.include_router(review_payment_statement_router)
api_router.include_router(list_users_router)
api_router.include_router(create_user_router)
api_router.include_router(update_user_router)
api_router.include_router(replace_user_permissions_router)
api_router.include_router(project_members_router)
api_router.include_router(reset_seed_router)
api_router.include_router(list_activity_router)
api_router.include_router(upload_document_router)
api_router.include_router(list_documents_router)
api_router.include_router(download_file_router)
api_router.include_router(mcp_connections_router)
api_router.include_router(assistant_router)
api_router.include_router(get_platform_integrations_router)
api_router.include_router(tenant_llm_settings_router)

# Backoffice de plataforma
api_router.include_router(platform_login_router)
api_router.include_router(get_platform_me_router)
api_router.include_router(list_module_catalog_router)
api_router.include_router(list_tenants_router)
api_router.include_router(create_tenant_router)
api_router.include_router(get_tenant_router)
api_router.include_router(update_tenant_router)
api_router.include_router(load_tenant_demo_data_router)
api_router.include_router(platform_list_tenant_users_router)
api_router.include_router(platform_create_tenant_user_router)
api_router.include_router(platform_update_tenant_user_router)
api_router.include_router(platform_replace_tenant_user_permissions_router)
api_router.include_router(platform_list_tenant_projects_router)
api_router.include_router(list_platform_admins_router)
api_router.include_router(create_platform_admin_router)
api_router.include_router(update_platform_admin_router)
api_router.include_router(platform_list_activity_router)

# Rutas públicas fuera del prefijo de la API: OAuth (/.well-known, /oauth) y servidor MCP (/mcp/{slug}).
public_router = APIRouter()
public_router.include_router(oauth_router)
public_router.include_router(mcp_router)
