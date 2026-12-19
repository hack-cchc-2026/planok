from src.core.exceptions.bad_request_exception import BadRequestException
from src.shared.constants.project_import_constants import (
    IMPORT_CONTROL_WEIGHT_MESSAGE,
    IMPORT_DATES_MESSAGE,
    IMPORT_DUPLICATE_ID_MESSAGE,
    IMPORT_WEIGHTS_MESSAGE,
)
from src.shared.enums.work_item_kind_enum import WorkItemKind
from src.shared.helpers.imports.allocate_largest_remainder_helper import TOTAL_BASIS_POINTS
from src.shared.schemas.import_proposal_schemas import ProposalWorkItemSchema


def validate_import_work_items(work_items: list[ProposalWorkItemSchema]) -> None:
    """Reglas de las partidas que se van a guardar: códigos únicos, pesos que suman 100 % y fechas en orden."""
    ids = [item.id.strip() for item in work_items]
    if len(set(ids)) != len(ids):
        raise BadRequestException(IMPORT_DUPLICATE_ID_MESSAGE, "workItems")

    if any(item.kind == WorkItemKind.CONTROL and item.weight_bp != 0 for item in work_items):
        raise BadRequestException(IMPORT_CONTROL_WEIGHT_MESSAGE, "workItems")

    if sum(item.weight_bp for item in work_items if item.kind == WorkItemKind.PAYMENT) != TOTAL_BASIS_POINTS:
        raise BadRequestException(IMPORT_WEIGHTS_MESSAGE, "workItems")

    if any(item.planned_start is not None and item.planned_start > item.planned_date for item in work_items):
        raise BadRequestException(IMPORT_DATES_MESSAGE, "workItems")
