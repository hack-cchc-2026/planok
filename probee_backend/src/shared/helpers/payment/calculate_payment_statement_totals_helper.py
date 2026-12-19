from dataclasses import dataclass

from src.shared.helpers.payment.round_amount_helper import round_amount
from src.shared.schemas.payment_statement_schemas import (
    PaymentStatementLineSchema,
    PaymentStatementTotalsSchema,
)

UF_CURRENCY = "UF"


@dataclass(frozen=True)
class ContractFigures:
    """Porcentajes del contrato de 0 a 100. Sin dato, 0."""

    overhead_pct: float = 0.0
    profit_pct: float = 0.0
    retention_pct: float = 0.0
    vat_pct: float = 0.0
    currency: str | None = None
    uf_value: float | None = None


def _share(amount: float, pct: float) -> float:
    return round_amount(amount * pct / 100)


def _percent(part: float, whole: float) -> float:
    return round(part * 100 / whole, 2) if whole > 0 else 0.0


def calculate_payment_statement_totals(
    lines: list[PaymentStatementLineSchema],
    contract: ContractFigures,
) -> PaymentStatementTotalsSchema:
    """Totales del período.

    Gastos generales y utilidades se pagan en proporción al costo directo verificado del período.
    Neto = costo directo del período + gastos generales + utilidades. La retención se descuenta del
    neto y el IVA se calcula sobre el neto. Total a pagar = neto - retención + IVA.
    """
    contracted = round_amount(sum(line.contracted_amount for line in lines))
    declared = round_amount(sum(line.contracted_amount * (line.declared_pct or 0.0) / 100 for line in lines))
    verified = round_amount(sum(line.accumulated_amount for line in lines))
    pending = round_amount(sum(line.pending_amount for line in lines))
    previous = round_amount(sum(line.previous_amount for line in lines))
    period = round_amount(sum(line.period_amount for line in lines))

    overhead = _share(period, contract.overhead_pct)
    profit = _share(period, contract.profit_pct)
    net = round_amount(period + overhead + profit)
    retention = _share(net, contract.retention_pct)
    vat = _share(net, contract.vat_pct)
    total = round_amount(net - retention + vat)

    total_clp = None
    if contract.currency == UF_CURRENCY and contract.uf_value:
        total_clp = round(total * contract.uf_value)

    return PaymentStatementTotalsSchema(
        contracted_direct_cost=contracted,
        declared_direct_cost=declared,
        verified_direct_cost=verified,
        pending_direct_cost=pending,
        previous_direct_cost=previous,
        period_direct_cost=period,
        overhead=overhead,
        profit=profit,
        net=net,
        retention=retention,
        vat=vat,
        total_to_pay=total,
        verified_pct=_percent(verified, contracted),
        declared_pct=_percent(declared, contracted),
        total_to_pay_clp=total_clp,
    )
