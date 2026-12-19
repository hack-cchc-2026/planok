"""Tarifas de referencia en dólares por millón de tokens (entrada, salida).

Son estimaciones con las tarifas públicas de lista a diciembre de 2026: no incluyen descuentos por caché,
procesamiento por lotes ni recargos de perfiles regionales. Se busca el prefijo más específico que coincida
con el nombre del modelo. Los modelos que no estén aquí se muestran solo con la cantidad de tokens.
"""

PRICING_AS_OF = "2026-12"
CURRENCY = "USD"

# (prefijo del modelo, USD por millón de tokens de entrada, USD por millón de tokens de salida)
MODEL_PRICES: tuple[tuple[str, float, float], ...] = (
    # Anthropic Claude (también en Bedrock, donde el id lleva prefijos como us.anthropic. o global.anthropic.)
    ("claude-opus-4-5", 5.0, 25.0),
    ("claude-opus-4-6", 5.0, 25.0),
    ("claude-opus-4", 15.0, 75.0),
    ("claude-sonnet", 3.0, 15.0),
    ("claude-haiku-4-5", 1.0, 5.0),
    ("claude-haiku-3-5", 0.8, 4.0),
    # OpenAI
    ("gpt-5.5-pro", 30.0, 180.0),
    ("gpt-5.5", 5.0, 30.0),
    ("gpt-5-mini", 0.25, 2.0),
    ("gpt-5-nano", 0.05, 0.4),
    ("gpt-5", 1.25, 10.0),
    ("gpt-4.1-mini", 0.4, 1.6),
    ("gpt-4.1", 2.0, 8.0),
    ("gpt-4o-mini", 0.15, 0.6),
    ("gpt-4o", 2.5, 10.0),
    # Google Gemini
    ("gemini-3-flash", 0.5, 3.0),
    ("gemini-3-pro", 2.0, 12.0),
    ("gemini-2.5-flash", 0.3, 2.5),
    ("gemini-2.5-pro", 1.25, 10.0),
)
