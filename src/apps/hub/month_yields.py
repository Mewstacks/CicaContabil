"""D-515: o rendimento da aplicação que o escritório lança uma vez no mês.

O extrato traz rendimento e imposto dia a dia; no Razão costuma haver um lançamento só, no fim do
mês. Aqui a soma líquida dos dois é comparada por mês. Nada é gravado."""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date
from typing import Any

from apps.hub.models import FinancialAccount, NormalizedMovement

YIELD = re.compile(r"\bREND(?:IMENTOS?|\b)|\bIRRF\b|\bIOF\b")
# (dia, sentido, centavos, lançamento) de cada registro livre de rendimento do Razão da conta
Booked = tuple[date, str, int, Any]


@dataclass(frozen=True)
class MonthYield:
    month: date
    statement_cents: int
    ledger_cents: int
    gross_cents: int = 0  # D-518: o que entrou e o que saiu no extrato
    discount_cents: int = 0
    booked_days: tuple[date, ...] = ()  # dias dos lançamentos de rendimento do Razão
    entries: tuple[Any, ...] = ()  # D-523: os lançamentos do Razão que entraram na soma

    @property
    def difference(self) -> int:
        return self.statement_cents - self.ledger_cents


def is_yield(text: object) -> bool:
    from apps.hub.account_discovery_suggest import plain

    return bool(YIELD.search(plain(text)))


def _signed(direction: str, cents: int) -> int:
    return abs(cents) if direction == NormalizedMovement.Direction.INFLOW else -abs(cents)


def month_yields(account: FinancialAccount, booked: list[Booked]) -> dict[Any, MonthYield]:
    """Movimento de rendimento sem lançamento próprio → a comparação do mês dele.

    Vazio quando a conta não é de aplicação ou o Razão do mês não tem rendimento sobrando."""
    from apps.hub.double_booking import SIMILAR_DAYS
    from apps.hub.upload_routing import _is_investment

    if not booked or not _is_investment(account.name):
        return {}
    months: dict[date, tuple[list[NormalizedMovement], list[Booked]]] = {}
    for item in booked:
        months.setdefault(item[0].replace(day=1), ([], []))[1].append(item)
    for movement in (
        NormalizedMovement.objects.filter(
            organization_id=account.organization_id,
            financial_account=account,
            source_file__origin="bank_statement",
            occurred_on__isnull=False,
        )
        .exclude(review_state=NormalizedMovement.ReviewState.IGNORED)
        .exclude(reconciliations__state="confirmed")
        .order_by("occurred_on", "pk")
    ):
        month = movement.occurred_on.replace(day=1) if movement.occurred_on else None
        if month in months and is_yield(movement.description):
            months[month][0].append(movement)
    result: dict[Any, MonthYield] = {}
    for month, (movements, records) in months.items():
        free = list(records)
        open_movements = []
        for movement in movements:  # o que tem lançamento próprio não entra na soma
            own = next(
                (
                    item
                    for item in free
                    if movement.occurred_on is not None
                    and item[1:3] == (movement.direction, abs(movement.amount_cents))
                    and abs((item[0] - movement.occurred_on).days) <= SIMILAR_DAYS
                ),
                None,
            )
            if own is None:
                open_movements.append(movement)
            else:
                free.remove(own)
        if not free or not open_movements:
            continue
        compared = MonthYield(
            month=month,
            statement_cents=sum(_signed(m.direction, m.amount_cents) for m in open_movements),
            ledger_cents=sum(_signed(direction, cents) for _day, direction, cents, _entry in free),
            gross_cents=sum(
                abs(m.amount_cents)
                for m in open_movements
                if m.direction == NormalizedMovement.Direction.INFLOW
            ),
            discount_cents=sum(
                abs(m.amount_cents)
                for m in open_movements
                if m.direction != NormalizedMovement.Direction.INFLOW
            ),
            booked_days=tuple(sorted(day for day, _direction, _cents, _entry in free)),
            entries=tuple(dict.fromkeys(item[3] for item in free)),
        )
        result.update({movement.pk: compared for movement in open_movements})
    return result
