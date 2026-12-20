import re

from src.shared.schemas.work_item_schema import WorkItemSchema


def edt_sort_key(work_item: WorkItemSchema) -> tuple:
    """Ordena por código EDT como números (3.2 antes que 3.10); sin código, al final y por id."""
    if not work_item.edt_code:
        return (1, (), work_item.id)
    parts = tuple(int(part) if part.isdigit() else 0 for part in re.split(r"[.\-]", work_item.edt_code))
    return (0, parts, work_item.id)
