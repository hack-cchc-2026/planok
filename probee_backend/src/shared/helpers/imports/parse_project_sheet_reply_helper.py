import json
import re

from pydantic import ValidationError

from src.shared.schemas.project_sheet_schema import ProjectSheetSchema

_JSON_OBJECT = re.compile(r"\{.*\}", re.DOTALL)


def parse_project_sheet_reply(text: str) -> ProjectSheetSchema | None:
    """El JSON de la respuesta del modelo, validado. Devuelve None si no hay un objeto válido.

    Acepta el objeto solo o dentro de un bloque de código o de texto. Un campo con un valor inválido se
    descarta (queda en null) en vez de perder toda la ficha.
    """
    match = _JSON_OBJECT.search(text or "")
    if match is None:
        return None
    try:
        data = json.loads(match.group(0))
    except json.JSONDecodeError:
        return None
    if not isinstance(data, dict):
        return None

    try:
        return ProjectSheetSchema.model_validate(data)
    except ValidationError as error:
        invalid = {str(issue["loc"][0]) for issue in error.errors() if issue["loc"]}
        cleaned = {key: value for key, value in data.items() if key not in invalid}
        try:
            return ProjectSheetSchema.model_validate(cleaned)
        except ValidationError:
            return None
