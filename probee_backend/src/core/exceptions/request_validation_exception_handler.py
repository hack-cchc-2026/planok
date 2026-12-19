from fastapi import Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


def describe_validation_error(error: dict) -> tuple[str, str]:
    """Devuelve (campo, mensaje) con la causa concreta cuando se conoce."""
    field = str(error["loc"][-1])
    kind = error.get("type", "")
    ctx = error.get("ctx") or {}
    label = f"«{field}»"

    if kind == "missing":
        return field, f"Falta el valor de {label}"
    if kind == "string_too_long":
        return field, f"{label} es demasiado largo (máximo {ctx.get('max_length')} caracteres)"
    if kind == "string_too_short":
        return field, f"{label} es demasiado corto (mínimo {ctx.get('min_length')} caracteres)"
    if kind == "string_pattern_mismatch":
        return field, f"{label} no tiene el formato esperado"
    if kind in ("greater_than", "greater_than_equal"):
        return field, f"{label} debe ser mayor{' o igual' if kind.endswith('equal') else ''} a {ctx.get('gt', ctx.get('ge'))}"
    if kind in ("less_than", "less_than_equal"):
        return field, f"{label} debe ser menor{' o igual' if kind.endswith('equal') else ''} a {ctx.get('lt', ctx.get('le'))}"
    if kind == "enum":
        return field, f"{label} no es una opción válida (permitidas: {ctx.get('expected')})"
    if kind == "value_error" and ctx.get("error"):
        reason = str(ctx["error"])
        # Los validadores propios escriben el motivo en español; los de librerías no se muestran.
        if any(char in reason for char in "áéíóúñ¿") or reason.startswith(("El ", "La ", "Los ", "Las ")):
            return field, f"{label}: {reason}"
    return field, f"El valor de {label} no es válido"


async def request_validation_exception_handler(
    request: Request,
    exception: RequestValidationError,
) -> JSONResponse:
    field, message = describe_validation_error(exception.errors()[0])

    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={
            "error": message,
            "field": field,
        },
    )
