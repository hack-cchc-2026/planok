"""Asignar partidas a recintos y proponer criterios al guardar la importación."""

# Partidas o recintos que se mandan al modelo en un mismo pedido.
MODEL_BATCH_SIZE = 40
MAX_ARRANGE_MODEL_TOKENS = 4_000
MAX_CRITERIA_PER_WORK_ITEM = 4
# Origen que se anota en los criterios que redactó el modelo.
AI_CRITERIA_SOURCE = "Sugerido por IA"

NO_PLAN_DOCUMENT_MESSAGE = "No hay un plano cargado: las partidas quedan sin recinto."
UNREADABLE_PLAN_MESSAGE = "No se pudo leer el plano: {error}"
NO_ZONES_MESSAGE = "El plano no trajo recintos que Probee pudiera reconocer: dibújalos en la vista del plano."
NO_ASSISTANT_MESSAGE = "El asistente no está configurado en la organización: se usaron solo las reglas y no se propusieron criterios."
MODEL_FAILED_MESSAGE = "No se pudo usar el modelo ({error}): se usaron solo las reglas."
LAYER_FAILED_MESSAGE = "No se pudo agregar la especialidad «{name}»: {error}"
