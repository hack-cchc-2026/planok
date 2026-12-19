from datetime import date

from pydantic import Field

from src.shared.schemas.api_schema import ApiSchema


class ProjectSheetSchema(ApiSchema):
    """Datos que el modelo extrae de la ficha del proyecto (PDF). Todo es opcional: lo que no dice queda en null."""

    name: str | None = Field(default=None, max_length=200)
    address: str | None = Field(default=None, max_length=300)
    owner_name: str | None = Field(default=None, max_length=200)
    contractor_name: str | None = Field(default=None, max_length=200)
    contract_mode: str | None = Field(default=None, max_length=100)
    retention_pct: float | None = Field(default=None, ge=0, le=100)
    currency: str | None = Field(default=None, max_length=10)
    contract_amount: float | None = Field(default=None, ge=0)
    start_date: date | None = None
    end_date: date | None = None
