from enum import StrEnum


class PaymentStatementStatus(StrEnum):
    DRAFT = "borrador"
    SUBMITTED = "enviado"
    APPROVED = "aprobado"
    OBSERVED = "observado"
