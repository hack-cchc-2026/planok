from datetime import date

from src.core.exceptions.bad_request_exception import BadRequestException
from src.shared.constants.project_constants import PROJECT_DATES_ORDER_MESSAGE


def validate_project_dates(start_date: date | None, end_date: date | None) -> None:
    """La fecha de término, si hay ambas, no puede ser anterior a la de inicio."""
    if start_date is not None and end_date is not None and end_date < start_date:
        raise BadRequestException(PROJECT_DATES_ORDER_MESSAGE, "endDate")
