from enum import StrEnum


class PermissionAction(StrEnum):
    READ = "read"
    WRITE = "write"
    APPROVE = "approve"
