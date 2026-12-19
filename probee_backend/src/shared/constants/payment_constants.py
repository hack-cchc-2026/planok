# Montos en la moneda del contrato (UF) con 2 decimales; en pesos, enteros.
AMOUNT_DECIMALS = 2
MAX_OBSERVATION_LENGTH = 1000
MIN_PROGRESS_PCT = 1
MAX_PROGRESS_PCT = 100

PAYMENT_STATEMENT_NOT_FOUND_MESSAGE = "No se encontró el estado de pago"
NO_BUDGET_MESSAGE = "El proyecto no tiene presupuesto cargado: impórtalo antes de preparar un estado de pago"
NO_PAYABLE_WORK_ITEMS_MESSAGE = "El proyecto no tiene partidas de pago"
OPEN_STATEMENT_MESSAGE = (
    "Ya hay un estado de pago sin aprobar ({number}). Recalcúlalo, envíalo o elimínalo antes de preparar otro"
)
CUTOFF_BEFORE_PREVIOUS_MESSAGE = "La fecha de corte debe ser posterior a la del estado de pago aprobado anterior ({date})"
STATEMENT_NOT_EDITABLE_MESSAGE = "Solo se puede recalcular o eliminar un estado de pago en borrador u observado"
STATEMENT_NOT_SUBMITTABLE_MESSAGE = "Solo se puede enviar un estado de pago en borrador u observado"
STATEMENT_NOT_REVIEWABLE_MESSAGE = "Solo se puede aprobar u observar un estado de pago enviado"
OBSERVATION_REQUIRED_MESSAGE = "Escribe qué hay que corregir para observar el estado de pago"
PAYMENT_MODE_LOCKED_MESSAGE = "El modo de pago no se puede cambiar: el proyecto ya tiene estados de pago"
PROGRESS_REQUIRED_MESSAGE = "En este proyecto se paga por avance parcial: indica el porcentaje de avance (1 a 100)"
PAYMENTS_ARCHIVED_MESSAGE = "El proyecto está archivado: no se pueden preparar ni cambiar estados de pago"
PAYMENTS_NEED_ACTIVE_PROJECT_MESSAGE = "Activa el proyecto antes de preparar un estado de pago"
MISSING_DECLARED_PROGRESS_MESSAGE = "{count} partidas no traen avance declarado en la Carta Gantt: se toman como 0 %"
