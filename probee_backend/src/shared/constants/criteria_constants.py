"""Propuestas de criterios de revisión desde las especialidades."""

PROPOSAL_ID_PREFIX = "CP-"
MAX_CRITERION_LENGTH = 300
MIN_CRITERION_LENGTH = 3
MAX_REVIEW_BATCH = 500
# Texto de la ficha que se manda al modelo (memorias técnicas). Más largo se corta.
MAX_NOTES_CHARS = 15_000
# Textos de una capa que se mandan al modelo, sin repetir.
MAX_LAYER_TEXTS = 40
MAX_MODEL_TOKENS = 4_000

PROPOSAL_NOT_FOUND_MESSAGE = "No se encontró la propuesta de criterio"
PROPOSAL_NOT_EDITABLE_MESSAGE = "Solo se puede editar un criterio propuesto (no aceptado ni descartado)"
NO_SOURCES_MESSAGE = (
    "No hay capas de especialidad ni planos de referencia para proponer criterios. "
    "Agrega las capas eléctrica, sanitaria o de estructura a una lámina."
)
NOT_DXF_LAYER_MESSAGE = "La capa «{name}» no es DXF: las reglas solo leen DXF. El modelo puede proponer desde la memoria."
UNREADABLE_DRAWING_MESSAGE = "No se pudo leer «{name}»: {error}"
NO_ASSISTANT_MESSAGE = "El asistente no está configurado en la organización: se propusieron criterios solo con reglas."
MODEL_FAILED_MESSAGE = "No se pudo usar el modelo ({error}): se propusieron criterios solo con reglas."
MODEL_UNREADABLE_MESSAGE = "La respuesta del modelo no traía criterios válidos: se usaron solo las reglas."
MODEL_DISCARDED_MESSAGE = "Se descartaron {count} criterios del modelo por partida inexistente, fuera de los pisos o repetidos."
