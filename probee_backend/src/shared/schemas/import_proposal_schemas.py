"""Propuesta de importación: lo que se leyó de la ficha, el presupuesto y la Gantt, con su origen."""

from datetime import date

from pydantic import Field

from src.shared.enums.project_document_type_enum import ProjectDocumentType
from src.shared.enums.work_item_kind_enum import WorkItemKind
from src.shared.schemas.api_schema import ApiSchema


class ProposalProjectSchema(ApiSchema):
    name: str | None = Field(default=None, max_length=200)
    address: str | None = Field(default=None, max_length=300)
    start_date: date | None = None
    end_date: date | None = None
    cutoff_date: date | None = None
    owner_name: str | None = Field(default=None, max_length=200)
    contractor_name: str | None = Field(default=None, max_length=200)
    contract_mode: str | None = Field(default=None, max_length=100)
    retention_pct: float | None = Field(default=None, ge=0, le=100)
    currency: str | None = Field(default=None, max_length=10)
    uf_value: float | None = Field(default=None, ge=0)
    vat_pct: float | None = Field(default=None, ge=0, le=100)
    overhead_pct: float | None = Field(default=None, ge=0, le=100)
    profit_pct: float | None = Field(default=None, ge=0, le=100)
    contract_amount: float | None = Field(default=None, ge=0)


class ProposalWorkItemSchema(ApiSchema):
    id: str = Field(min_length=1, max_length=50)
    name: str = Field(min_length=1, max_length=200)
    edt_code: str | None = Field(default=None, max_length=30)
    chapter: str | None = Field(default=None, max_length=200)
    level: int | None = Field(default=None, ge=-20, le=200)
    planned_start: date | None = None
    planned_date: date
    weight_bp: int = Field(ge=0, le=10_000)
    kind: WorkItemKind
    declared_pct: float | None = Field(default=None, ge=0, le=100)
    planned_pct: float | None = None
    source: str | None = Field(default=None, max_length=200)
    # Transcrita por el modelo desde un PDF: la persona la revisa antes de aplicar.
    read_by_model: bool = False
    page: int | None = Field(default=None, ge=1)


class ProposalChapterSchema(ApiSchema):
    code: str
    name: str
    # Vacío para quien no ve el presupuesto (sin budget:read).
    direct_cost: float | None
    payment_item_count: int
    source: str
    read_by_model: bool = False
    page: int | None = None


class ProposalBudgetSchema(ApiSchema):
    sheet_name: str
    # Vacío para quien no ve el presupuesto (sin budget:read).
    direct_cost: float | None
    item_count: int
    read_by_model: bool = False
    chapters: list[ProposalChapterSchema]


class ProposalWarningSchema(ApiSchema):
    # presupuesto, gantt, ficha o propuesta (cuando sale de cruzar los archivos).
    origin: str
    message: str


class ProposalDocumentSchema(ApiSchema):
    file_id: str
    filename: str
    doc_type: ProjectDocumentType


class ImportProposalSchema(ApiSchema):
    project: ProposalProjectSchema
    # Archivo, hoja y fila de donde salió cada dato del proyecto (por nombre de campo en camelCase).
    sources: dict[str, str]
    # Campos del proyecto (camelCase) que leyó el modelo: la ficha y lo que venga de un PDF.
    model_fields: list[str] = Field(default_factory=list)
    budget: ProposalBudgetSchema | None = None
    work_items: list[ProposalWorkItemSchema]
    warnings: list[ProposalWarningSchema]
    documents: list[ProposalDocumentSchema]
    weight_sum_bp: int
    payment_item_count: int
    control_item_count: int


class ApplyImportSchema(ApiSchema):
    """Lo que la persona revisó y aprobó. El presupuesto se vuelve a leer del archivo en el servidor."""

    project: ProposalProjectSchema
    work_items: list[ProposalWorkItemSchema] = Field(min_length=1, max_length=2000)
