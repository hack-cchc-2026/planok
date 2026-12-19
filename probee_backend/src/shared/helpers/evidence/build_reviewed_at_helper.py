from datetime import date, datetime


def build_reviewed_at(simulated_today: date, now: datetime) -> datetime:
    return datetime.combine(simulated_today, now.timetz())
