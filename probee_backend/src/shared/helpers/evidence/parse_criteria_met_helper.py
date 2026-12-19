import json

from src.core.exceptions.bad_request_exception import BadRequestException

INVALID_CRITERIA_MESSAGE = "Los criterios marcados no son válidos"


def parse_criteria_met(raw_value: str) -> list[str]:
    try:
        criteria = json.loads(raw_value)
    except json.JSONDecodeError as error:
        raise BadRequestException(INVALID_CRITERIA_MESSAGE, "criteriaMet") from error

    is_list_of_text = isinstance(criteria, list) and all(
        isinstance(criterion, str) for criterion in criteria
    )

    if not is_list_of_text:
        raise BadRequestException(INVALID_CRITERIA_MESSAGE, "criteriaMet")

    return criteria
