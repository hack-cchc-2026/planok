from enum import StrEnum


class Role(StrEnum):
    AUDITOR = "auditor"
    REVIEWER = "revisor"
    CLIENT = "mandante"
