from src.shared.schemas.api_schema import ApiSchema


class ProjectContractSchema(ApiSchema):
    """Datos del contrato importados de la ficha y del presupuesto. Porcentajes de 0 a 100."""

    owner_name: str | None = None
    contractor_name: str | None = None
    contract_mode: str | None = None
    retention_pct: float | None = None
    currency: str | None = None
    uf_value: float | None = None
    vat_pct: float | None = None
    overhead_pct: float | None = None
    profit_pct: float | None = None
