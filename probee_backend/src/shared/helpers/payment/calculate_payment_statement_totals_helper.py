from dataclasses import dataclass
from decimal import Decimal

from src.shared.constants.payment_constants import FULL_PCT, PCT_QUANTUM
from src.shared.helpers.payment.money_helper import round_amount, to_clp
from src.shared.schemas.payment_statement_schemas import (
    PaymentStatementClpTotalsSchema,
    PaymentStatementLineSchema,
    PaymentStatementTotalsSchema,
)

UF_CURRENCY = "UF"
CLP_CURRENCY = "CLP"


@dataclass(frozen=True)
class ContractFigures:
    """Cifras del contrato que usa el estado de pago. Porcentajes de 0 a 100; sin dato, 0."""

    overhead_pct: Decimal = Decimal(0)
    profit_pct: Decimal = Decimal(0)
    retention_pct: Decimal = Decimal(0)
    vat_pct: Decimal = Decimal(0)
    currency: str | None = None
    uf_value: Decimal | None = None


def _share(amount: Decimal, pct: Decimal) -> Decimal:
    return round_amount(amount * pct / FULL_PCT)


def percent_of(part: Decimal, whole: Decimal) -> Decimal:
    return (part * FULL_PCT / whole).quantize(PCT_QUANTUM) if whole > 0 else Decimal("0.00")


def calculate_payment_statement_totals(
    lines: list[PaymentStatementLineSchema],
    contract: ContractFigures,
) -> PaymentStatementTotalsSchema:
    """Totales de un estado de pago, en la moneda del contrato y con 2 decimales.

    - Costo directo del período = suma de los montos del período de las partidas (lo verificado).
    - Gastos generales y utilidades: su % del contrato sobre el costo directo del período.
    - Neto = costo directo del período + gastos generales + utilidades.
    - Retención = su % sobre el neto. IVA = su % sobre el neto.
    - Total a pagar = neto + IVA − retención.
    Cada monto se redondea a 2 decimales antes de usarlo en el siguiente.
    """
    contracted = round_amount(sum((line.contracted_amount for line in lines), Decimal(0)))
    declared = round_amount(
        sum((line.contracted_amount * (line.declared_pct or Decimal(0)) / FULL_PCT for line in lines), Decimal(0))
    )
    verified = round_amount(sum((line.accumulated_amount for line in lines), Decimal(0)))
    pending = round_amount(sum((line.pending_amount for line in lines), Decimal(0)))
    previous = round_amount(sum((line.previous_amount for line in lines), Decimal(0)))
    period = round_amount(sum((line.period_amount for line in lines), Decimal(0)))
    overhead = _share(period, contract.overhead_pct)
    profit = _share(period, contract.profit_pct)
    net = round_amount(period + overhead + profit)
    retention = _share(net, contract.retention_pct)
    vat = _share(net, contract.vat_pct)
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
        total_to_pay=round_amount(net + vat - retention),
        verified_pct=percent_of(verified, contracted),
        declared_pct=percent_of(declared, contracted),
    )


def convert_totals_to_clp(
    totals: PaymentStatementTotalsSchema,
    contract: ContractFigures,
) -> PaymentStatementClpTotalsSchema | None:
    """Los totales del período en pesos enteros: en UF se multiplican por el valor UF y se redondean
    al peso; en pesos solo se redondean. Sin valor UF (o con otra moneda), no hay pesos."""
    if contract.currency == UF_CURRENCY and contract.uf_value:
        rate = contract.uf_value
    elif contract.currency == CLP_CURRENCY:
        rate = Decimal(1)
    else:
        return None
    return PaymentStatementClpTotalsSchema(
        **{
            field: to_clp(getattr(totals, field), rate)
            for field in PaymentStatementClpTotalsSchema.model_fields
        }
    )
