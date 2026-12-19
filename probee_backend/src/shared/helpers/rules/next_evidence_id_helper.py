import re

_EVIDENCE_ID = re.compile(r"^E(\d+)$")


def next_evidence_id(existing_ids: list[str]) -> str:
    numbers = [int(match.group(1)) for item in existing_ids if (match := _EVIDENCE_ID.match(item))]
    return f"E{max(numbers, default=0) + 1}"
