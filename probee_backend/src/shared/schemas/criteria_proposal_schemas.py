from datetime import datetime

from pydantic import Field

from src.shared.constants.criteria_constants import MAX_CRITERION_LENGTH, MAX_REVIEW_BATCH, MIN_CRITERION_LENGTH
from src.shared.enums.criteria_method_enum import CriteriaMethod
from src.shared.enums.criteria_proposal_status_enum import CriteriaProposalStatus
from src.shared.enums.criteria_source_kind_enum import CriteriaSourceKind
from src.shared.enums.criterion_discipline_enum import CriterionDiscipline
from src.shared.schemas.api_schema import ApiSchema


class CriteriaProposalSchema(ApiSchema):
    id: str
    work_item_id: str
    work_item_name: str
    edt_code: str | None = None
    level: int | None = None
    sheet_id: str | None = None
    text: str
    discipline: CriterionDiscipline
    source_kind: CriteriaSourceKind
    source_ref: str
    method: CriteriaMethod
    status: CriteriaProposalStatus
    created_at: datetime
    created_by: str
    reviewed_at: datetime | None = None
    reviewed_by: str | None = None


class GenerateCriteriaSchema(ApiSchema):
    # Sin lámina: todas las láminas del proyecto.
    sheet_id: str | None = Field(default=None, max_length=50)
    use_model: bool = True


class GenerateCriteriaResultSchema(ApiSchema):
    created: int
    by_rules: int
    by_model: int
    # Ya estaban en la partida, ya se habían propuesto o se repetían.
    repeated: int
    used_model: bool
    warnings: list[str]
    proposals: list[CriteriaProposalSchema]


class ReviewCriteriaSchema(ApiSchema):
    ids: list[str] = Field(min_length=1, max_length=MAX_REVIEW_BATCH)


class ReviewCriteriaResultSchema(ApiSchema):
    proposals: list[CriteriaProposalSchema]
    # Propuestas que no se podían aceptar o descartar en su estado (ya aceptadas, descartadas o inexistentes).
    skipped: int


class UpdateCriteriaProposalSchema(ApiSchema):
    text: str = Field(min_length=MIN_CRITERION_LENGTH, max_length=MAX_CRITERION_LENGTH)


class QualityCriteriaResultSchema(ApiSchema):
    """Resultado de pedirle al modelo criterios de calidad para las partidas sin criterios."""

    work_items_with_new_criteria: int = 0
    used_model: bool = False
    warnings: list[str] = []
