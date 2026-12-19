from datetime import date, datetime
from zoneinfo import ZoneInfo

from src.shared.constants.project_constants import PROJECT_TIMEZONE
from src.shared.schemas.project_schema import ProjectSchema


def resolve_project_today(project: ProjectSchema, now: datetime) -> date:
    """Fecha de trabajo del proyecto: su fecha de corte o, si no tiene, la fecha de hoy en Chile."""
    if project.cutoff_date is not None:
        return project.cutoff_date

    return now.astimezone(ZoneInfo(PROJECT_TIMEZONE)).date()
