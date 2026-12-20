"""Lo que el modelo transcribe de un presupuesto o una Gantt en PDF, validado con Pydantic.

Solo transcribe: los cálculos y verificaciones los hacen los mismos helpers que leen el Excel.
"""

from datetime import date

from pydantic import BaseModel, ConfigDict, Field, field_validator

from src.shared.helpers.imports.parse_date_helper import parse_date
from src.shared.helpers.imports.parse_number_helper import parse_number


class _ModelRow(BaseModel):
    model_config = ConfigDict(populate_by_name=True, extra="ignore")


def _number(value: object) -> float | None:
    if value in (None, ""):
        return None
    number = parse_number(value)
    if number is None:
        raise ValueError("no es un número")
    return number


def _date(value: object) -> date | None:
    if value in (None, ""):
        return None
    parsed = parse_date(value)
    if parsed is None:
        raise ValueError("no es una fecha")
    return parsed


class BudgetRowTranscription(_ModelRow):
    page: int = Field(ge=1, le=1000)
    code: str = Field(min_length=1, max_length=30)
    description: str = Field(default="", max_length=300)
    unit: str | None = Field(default=None, max_length=20)
    quantity: float | None = None
    unit_price: float | None = Field(default=None, alias="unitPrice")
    total: float | None = None
    chapter: str | None = Field(default=None, max_length=200)

    @field_validator("code", mode="before")
    @classmethod
    def _code(cls, value: object) -> object:
        return str(value).strip().rstrip(".") if isinstance(value, int | float | str) else value

    @field_validator("quantity", "unit_price", "total", mode="before")
    @classmethod
    def _numbers(cls, value: object) -> float | None:
        return _number(value)


class BudgetParametersTranscription(_ModelRow):
    page: int | None = Field(default=None, ge=1, le=1000)
    currency: str | None = Field(default=None, max_length=10)
    uf_value: float | None = Field(default=None, alias="ufValue", ge=0)
    overhead_pct: float | None = Field(default=None, alias="overheadPct", ge=0, le=100)
    profit_pct: float | None = Field(default=None, alias="profitPct", ge=0, le=100)
    vat_pct: float | None = Field(default=None, alias="vatPct", ge=0, le=100)

    @field_validator("uf_value", "overhead_pct", "profit_pct", "vat_pct", mode="before")
    @classmethod
    def _numbers(cls, value: object) -> float | None:
        return _number(value)


class GanttRowTranscription(_ModelRow):
    page: int = Field(ge=1, le=1000)
    activity_id: str | None = Field(default=None, alias="id", max_length=20)
    edt_code: str = Field(alias="edt", min_length=1, max_length=30)
    name: str = Field(min_length=1, max_length=300)
    duration_days: float | None = Field(default=None, alias="durationDays")
    start: date | None = None
    end: date | None = None
    planned_pct: float | None = Field(default=None, alias="plannedPct", ge=0, le=100)
    actual_pct: float | None = Field(default=None, alias="actualPct", ge=0, le=100)
    predecessors: str | None = Field(default=None, max_length=200)

    @field_validator("activity_id", "edt_code", "predecessors", mode="before")
    @classmethod
    def _text(cls, value: object) -> object:
        if isinstance(value, float) and value.is_integer():
            value = int(value)
        return str(value).strip().rstrip(".") if isinstance(value, int | float | str) else value

    @field_validator("duration_days", "planned_pct", "actual_pct", mode="before")
    @classmethod
    def _numbers(cls, value: object) -> float | None:
        return _number(value)

    @field_validator("start", "end", mode="before")
    @classmethod
    def _dates(cls, value: object) -> date | None:
        return _date(value)


class PdfTranscriptionSchema(BaseModel):
    """Resultado guardado en el resumen del archivo, para no volver a llamar al modelo."""

    model_config = ConfigDict(populate_by_name=True)

    kind: str
    total_pages: int = Field(alias="totalPages")
    pages_read: list[int] = Field(default_factory=list, alias="pagesRead")
    budget_rows: list[BudgetRowTranscription] = Field(default_factory=list, alias="budgetRows")
    direct_cost: float | None = Field(default=None, alias="directCost")
    direct_cost_page: int | None = Field(default=None, alias="directCostPage")
    parameters: BudgetParametersTranscription | None = None
    activities: list[GanttRowTranscription] = Field(default_factory=list)
    cutoff_date: date | None = Field(default=None, alias="cutoffDate")
    cutoff_page: int | None = Field(default=None, alias="cutoffPage")
    warnings: list[str] = Field(default_factory=list)
