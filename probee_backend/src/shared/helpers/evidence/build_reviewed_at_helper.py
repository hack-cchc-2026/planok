from datetime import date, datetime


def build_reviewed_at(project_today: date, now: datetime) -> datetime:
    return datetime.combine(project_today, now.timetz())
