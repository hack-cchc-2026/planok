"""Lo que leen los lectores puros del presupuesto y de la Gantt, con el origen de cada dato."""

from datetime import date

from src.shared.schemas.api_schema import ApiSchema


class BudgetChapterReadSchema(ApiSchema):
    code: str
    name: str
    direct_cost: float
    source: str
    # Página del PDF cuando lo transcribió el modelo; None si viene de una planilla.
    page: int | None = None


class BudgetItemReadSchema(ApiSchema):
    code: str
    chapter_code: str
    description: str
    unit: str | None = None
    quantity: float | None = None
    unit_price: float | None = None
    total: float
    source: str
    page: int | None = None


class BudgetParametersSchema(ApiSchema):
    currency: str | None = None
    uf_value: float | None = None
    overhead_pct: float | None = None
    profit_pct: float | None = None
    vat_pct: float | None = None
    source: str | None = None


class BudgetReadSchema(ApiSchema):
    sheet_name: str
    chapters: list[BudgetChapterReadSchema]
    items: list[BudgetItemReadSchema]
    # Costo directo: el declarado en la planilla o, si no hay, la suma de los capítulos.
    direct_cost: float
    parameters: BudgetParametersSchema
    warnings: list[str]
    # Transcrito por el modelo desde un PDF (y no leído de una planilla).
    read_by_model: bool = False


class GanttActivityReadSchema(ApiSchema):
    row: int
    activity_id: str | None = None
    edt_code: str
    name: str
    duration_days: float
    predecessors: str | None = None
    start: date | None = None
    end: date | None = None
    planned_pct: float | None = None
    actual_pct: float | None = None
    # Fila resumen: su EDT agrupa otras filas (capítulo o subcapítulo), no es una partida.
    is_summary: bool
    chapter_code: str
    level: int | None = None
    source: str
    page: int | None = None


class GanttReadSchema(ApiSchema):
    sheet_name: str
    # Nombre del archivo, para indicar de dónde salió cada fecha.
    filename: str = ""
    activities: list[GanttActivityReadSchema]
    cutoff_date: date | None = None
    warnings: list[str]
    read_by_model: bool = False
