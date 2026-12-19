from src.shared.constants.llm_pricing_constants import CURRENCY, MODEL_PRICES, PRICING_AS_OF

TOKENS_PER_PRICE_UNIT = 1_000_000
PRICES_LONGEST_FIRST = tuple(sorted(MODEL_PRICES, key=lambda item: len(item[0]), reverse=True))


def find_model_price(model: str) -> tuple[float, float] | None:
    """Tarifa (entrada, salida) por millón de tokens, o None si el modelo no tiene tarifa conocida."""
    name = (model or "").lower()
    for prefix, input_price, output_price in PRICES_LONGEST_FIRST:
        if prefix in name:
            return input_price, output_price
    return None


def estimate_llm_usage(provider: str, model: str, input_tokens: int, output_tokens: int, calls: int) -> dict:
    """Consumo y costo estimado: cantidad (Q) por precio (P) de cada lado, más el total."""
    usage: dict = {
        "provider": provider,
        "model": model,
        "calls": calls,
        "inputTokens": input_tokens,
        "outputTokens": output_tokens,
        "totalTokens": input_tokens + output_tokens,
        "pricing": None,
        "cost": None,
    }
    price = find_model_price(model)
    if price is None:
        return usage
    input_price, output_price = price
    input_cost = input_tokens * input_price / TOKENS_PER_PRICE_UNIT
    output_cost = output_tokens * output_price / TOKENS_PER_PRICE_UNIT
    usage["pricing"] = {
        "currency": CURRENCY,
        "inputPerMillion": input_price,
        "outputPerMillion": output_price,
        "asOf": PRICING_AS_OF,
    }
    usage["cost"] = {
        "input": round(input_cost, 6),
        "output": round(output_cost, 6),
        "total": round(input_cost + output_cost, 6),
    }
    return usage
