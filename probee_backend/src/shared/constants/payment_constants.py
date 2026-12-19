from decimal import Decimal

# Montos en UF (o la moneda del contrato) con 2 decimales; en pesos, enteros.
AMOUNT_QUANTUM = Decimal("0.01")
PCT_QUANTUM = Decimal("0.01")
FULL_PCT = Decimal(100)
MAX_REVIEW_COMMENT_LENGTH = 1000
MIN_PROGRESS_PCT = 0
MAX_PROGRESS_PCT = 100

PAYMENT_STATEMENT_NOT_FOUND_MESSAGE = "No se encontró el estado de pago"
PAYMENT_LINE_NOT_FOUND_MESSAGE = "La partida no está en este estado de pago"
NO_BUDGET_MESSAGE = "El proyecto no tiene presupuesto cargado: impórtalo antes de preparar un estado de pago"
NO_PAYABLE_WORK_ITEMS_MESSAGE = "El proyecto no tiene partidas de pago con peso"
OPEN_STATEMENT_MESSAGE = (
    "Ya hay un estado de pago sin aprobar ({number}): termínalo antes de preparar otro"
)
CUTOFF_BEFORE_PREVIOUS_MESSAGE = "La fecha de corte debe ser posterior a la del estado de pago aprobado anterior ({date})"
STATEMENT_NOT_EDITABLE_MESSAGE = "Solo se puede cambiar un estado de pago en borrador u observado"
STATEMENT_NOT_SUBMITTABLE_MESSAGE = "Solo se puede enviar un estado de pago en borrador u observado"
STATEMENT_NOT_REVIEWABLE_MESSAGE = "Solo se puede aprobar u observar un estado de pago enviado"
PAYMENT_MODE_LOCKED_MESSAGE = "El modo de pago no se puede cambiar: el proyecto ya tiene estados de pago"
PROGRESS_OUT_OF_RANGE_MESSAGE = "El avance de la partida debe estar entre 0 y 100 %"
PAYMENTS_ARCHIVED_MESSAGE = "El proyecto está archivado: no se pueden preparar ni cambiar estados de pago"
PAYMENTS_NEED_ACTIVE_PROJECT_MESSAGE = "Activa el proyecto antes de preparar un estado de pago"
MISSING_DECLARED_PROGRESS_MESSAGE = "{count} partidas no traen avance declarado en la Carta Gantt: se toman como 0 %"
