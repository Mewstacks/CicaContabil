"""D-451: one bank item against several Razão records of the same day, or the reverse.

Synthetic data only: every bank line and Razão record is dated 15/10/2026 (see `_october`).
"""

from __future__ import annotations

from datetime import date

import pytest
from tests.test_depara_ledger import BASE, _load, setup  # noqa: F401
from tests.test_direct_use import _october, enabled  # noqa: F401

from apps.hub.auto_confirm import AUTO_NOTE, GROUP_NOTE, auto_confirm_exact
from apps.hub.models import MovementReconciliation, NormalizedMovement
from apps.hub.reconciliation_service import undo_reconciliation

pytestmark = pytest.mark.django_db


def _load_october(case, bank, ledger, capture):
    with capture(execute=True):
        _load(case, BASE)
        return _october(case, bank, ledger)


def _allocations(source):
    return list(
        MovementReconciliation.objects.filter(
            movement__source_file=source, state=MovementReconciliation.State.CONFIRMED
        ).select_related("movement", "entry")
    )


def test_bank_items_summed_in_one_razao_record_are_conferred(
    enabled,  # noqa: F811
    django_capture_on_commit_callbacks,
):
    """Cobrança: each boleto credited apart, one receipt a day in the Razão."""
    bank = [("CRED LIQUIDACAO COBRANCA", 10000), ("CRED LIQUIDACAO COBRANCA", 25000)]
    bank += [("CRED LIQUIDACAO COBRANCA", 5000)]
    ledger = [("RECEBIMENTO COBRANCA", 40000, "4.1")]
    source = _load_october(enabled, bank, ledger, django_capture_on_commit_callbacks)
    allocations = _allocations(source)
    assert sorted(a.amount_cents for a in allocations) == [5000, 10000, 25000]
    assert len({a.entry_id for a in allocations}) == 1
    assert all(a.evidence["note"] == GROUP_NOTE and a.evidence["automatic"] for a in allocations)


def test_one_bank_item_split_in_the_razao_is_conferred(
    enabled,  # noqa: F811
    django_capture_on_commit_callbacks,
):
    """Boleto pago: principal and interest in the Razão; payroll: one record per employee."""
    bank = [("PAGAMENTO DE BOLETO", -215043)]
    ledger = [("PAGTO CFE NF", -215010, "4.1"), ("PGTO JUROS", -33, "4.1")]
    source = _load_october(enabled, bank, ledger, django_capture_on_commit_callbacks)
    allocations = _allocations(source)
    assert sorted(a.amount_cents for a in allocations) == [33, 215010]
    assert len({a.movement_id for a in allocations}) == 1
    assert len({a.entry_id for a in allocations}) == 2


def test_different_sums_and_many_against_many_stay_for_the_person(
    enabled,  # noqa: F811
    django_capture_on_commit_callbacks,
):
    bank = [("PIX A", -30000), ("PIX B", -20000), ("TARIFA", 1000)]
    # Outflows: two against two with the same sum -> left alone. Inflow: sums differ -> left alone.
    ledger = [("PIX", -25000, "4.1"), ("PIX", -25000, "4.1"), ("CREDITO", 999, "4.1")]
    source = _load_october(enabled, bank, ledger, django_capture_on_commit_callbacks)
    assert _allocations(source) == []


def test_exact_pairs_come_first_and_the_rest_of_the_day_forms_the_group(
    enabled,  # noqa: F811
    django_capture_on_commit_callbacks,
):
    bank = [("LIQUIDACAO BOLETO 777", -4321), ("PIX A", -30000), ("PIX B", -20000)]
    ledger = [("LIQUIDACAO BOLETO 777", -4321, "4.1"), ("PAGAMENTOS", -50000, "4.1")]
    source = _load_october(enabled, bank, ledger, django_capture_on_commit_callbacks)
    notes = {abs(a.movement.amount_cents): a.evidence["note"] for a in _allocations(source)}
    assert notes == {4321: AUTO_NOTE, 30000: GROUP_NOTE, 20000: GROUP_NOTE}


def test_other_offices_keep_groups_unconferred(
    setup,  # noqa: F811
    django_capture_on_commit_callbacks,
):
    bank = [("CRED A", 10000), ("CRED B", 25000)]
    source = _load_october(
        setup, bank, [("RECEBIMENTO", 35000, "4.1")], django_capture_on_commit_callbacks
    )
    assert _allocations(source) == []


def test_a_group_someone_undid_is_never_redone(
    enabled,  # noqa: F811
    django_capture_on_commit_callbacks,
):
    bank = [("CRED A", 10000), ("CRED B", 25000)]
    source = _load_october(
        enabled, bank, [("RECEBIMENTO", 35000, "4.1")], django_capture_on_commit_callbacks
    )
    first = next(a for a in _allocations(source) if a.amount_cents == 10000)
    undo_reconciliation(reconciliation=first, actor=enabled["user"])
    auto_confirm_exact(source=source, month=date(2026, 10, 1), actor=enabled["user"])
    assert [a.amount_cents for a in _allocations(source)] == [25000]
    # Undoing the rest frees the whole day, but the undone movement keeps it with the person.
    undo_reconciliation(reconciliation=_allocations(source)[0], actor=enabled["user"])
    auto_confirm_exact(source=source, month=date(2026, 10, 1), actor=enabled["user"])
    assert _allocations(source) == []
    assert NormalizedMovement.objects.filter(source_file=source).count() == 2
