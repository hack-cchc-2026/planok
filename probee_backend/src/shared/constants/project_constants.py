# Los pesos de las partidas se guardan en centésimas de punto: 10.000 equivale al 100% de la obra.
BASIS_POINTS_PER_PERCENT = 100
TOTAL_WEIGHT_BP = 100 * BASIS_POINTS_PER_PERCENT

# Sin fecha de corte, un proyecto trabaja con la fecha de hoy en Chile.
PROJECT_TIMEZONE = "America/Santiago"

MAX_PROJECT_NAME_LENGTH = 200
DEFAULT_GEOFENCE_RADIUS_M = 150.0
PROJECT_NOT_FOUND_MESSAGE = "No se encontró el proyecto"
NO_ACTIVE_PROJECT_MESSAGE = "No hay un proyecto activo"
MAX_PROJECT_ADDRESS_LENGTH = 300
PROJECT_ARCHIVED_EVIDENCE_MESSAGE = (
    "El proyecto está archivado: no se pueden registrar evidencias ni adjuntarles videos o audios"
)
PROJECT_DATES_ORDER_MESSAGE = "La fecha de término no puede ser anterior a la de inicio"
