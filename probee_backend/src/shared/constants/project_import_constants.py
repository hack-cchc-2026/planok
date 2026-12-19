MAX_IMPORT_FILES = 10
IMPORT_ONLY_DRAFT_MESSAGE = "Solo se cargan documentos y partidas a un proyecto en borrador"
IMPORT_WITH_EVIDENCES_MESSAGE = (
    "El proyecto ya tiene evidencias registradas: no se pueden reemplazar sus partidas"
)
IMPORT_TOO_MANY_FILES_MESSAGE = "Sube hasta 10 archivos a la vez"
IMPORT_NO_FILES_MESSAGE = "Elige al menos un archivo"
IMPORT_WEIGHTS_MESSAGE = "Los pesos de las partidas de pago deben sumar 100 %"
IMPORT_DUPLICATE_ID_MESSAGE = "Hay partidas con el mismo código"
IMPORT_CONTROL_WEIGHT_MESSAGE = "Las partidas de control pesan 0"
IMPORT_DATES_MESSAGE = "La fecha de inicio de una partida no puede ser posterior a su fecha de término"
SHEET_LLM_DISABLED_MESSAGE = (
    "El asistente de la organización está deshabilitado: la ficha no se leyó. Completa los datos del proyecto a mano."
)
SHEET_TOO_LARGE_MESSAGE = "La ficha es demasiado grande para leerla con el asistente: completa los datos a mano."
SHEET_UNREADABLE_MESSAGE = "No pude leer los datos de la ficha: complétalos a mano."
