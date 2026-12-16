"""D-514: “Para você decidir” recolhido e agrupado por histórico. Dados fictícios."""

from __future__ import annotations

import pytest
from django.urls import reverse
from tests.test_depara_ledger import setup  # noqa: F401  (fixture reuse)
from tests.test_month_close import office  # noqa: F401
from tests.test_month_missing import ready  # noqa: F401
from tests.test_month_rules import FEE, _rule, _summary, no_rules, with_ledger  # noqa: F401

from apps.hub.flagged_groups import flagged_groups, with_groups

PLAIN = "sem caixa do cliente e sem título de valor exato para identificar o movimento"


def _row(day, amount, description, account="APLICACAO", reasons=(PLAIN,), **action):
    return {
        "account": account,
        "date": f"2026-11-{day:02d}",
        "date_label": f"{day:02d}/11/2026",
        "amount": amount,
        "description": description,
        "reasons": list(reasons),
        "action": {"movement_url": f"/m/{day}", **action},
    }


def test_same_history_becomes_one_line_with_count_period_and_total():
    groups = flagged_groups(
        [
            _row(5, "1.010,54", "RENDIMENTOS"),
            _row(5, "-2,37", "IRRF SOBRE RENDIMENTOS"),
            _row(30, "0,60", "Rendimentos "),
            _row(9, "-0,13", "IRRF SOBRE RENDIMENTOS"),
            _row(19, "-2.908,00", "PAGTO NF 423", account="extrato"),
        ]
    )
    assert [(g["description"], g["account"], g["count"], g["total"]) for g in groups] == [
        ("RENDIMENTOS", "APLICACAO", 2, "1.011,14"),
        ("IRRF SOBRE RENDIMENTOS", "APLICACAO", 2, "-2,50"),
        ("PAGTO NF 423", "", 1, "-2.908,00"),
    ]
    assert groups[0]["period"] == "05/11/2026 a 30/11/2026"
    assert groups[2]["period"] == "19/11/2026"
    assert all(group["reasons"] == [] for group in groups)  # o motivo comum não se repete


def test_direction_account_reason_and_rule_keep_lines_apart():
    rows = [
        _row(1, "10,00", "PIX"),
        _row(2, "-10,00", "PIX"),
        _row(3, "10,00", "PIX", account="CAIXA"),
        _row(4, "10,00", "PIX", reasons=("a regra lança na conta 1",)),
        _row(5, "10,00", "PIX", rule_id="r1", accounts="débito 1 · crédito 2"),
    ]
    groups = flagged_groups(rows)
    assert len(groups) == 5
    assert groups[0]["action"]["rule_id"] == "r1"  # com regra para aprovar, vem primeiro
    assert ["a regra lança na conta 1"] in [group["reasons"] for group in groups]
    assert sum(group["count"] for group in groups) == len(rows)


def test_summary_without_rows_is_untouched():
    data = {"flagged": [], "total": 2}
    assert with_groups(data) is data


def test_what_the_table_already_shows_is_not_grouped_again():
    rows = [_row(5, "1,00", "PIX", movement_id="m1"), _row(6, "2,00", "PIX", movement_id="m2")]
    data = with_groups({"flagged": rows}, frozenset({"m1"}))
    assert [group["total"] for group in data["flagged_groups"]] == ["2,00"]
    assert "flagged_groups" not in with_groups({"flagged": rows}, frozenset({"m1", "m2"}))


@pytest.mark.django_db
def test_page_shows_one_open_line_and_one_approval_per_group(no_rules):  # noqa: F811
    ready = no_rules  # noqa: F811
    summary = _summary(ready)
    summary.summary["flagged"] = [FEE, {**FEE, "date_label": "16/10/2026"}]
    summary.save(update_fields=["summary"])
    _rule(ready, "DE-PARA Razão tarifa", r"^\W*TARIFA\b", state="draft")
    html = (
        ready["client"]
        .get(reverse("hub:reconciliation-source-review", args=[ready["source"].pk]))
        .content.decode()
    )
    assert (
        '<details class="month-fold flagged-fold" id="para-voce-decidir" tabindex="-1" open>'
        in html
    )
    assert "Para você decidir (2)" in html and "O que fazer" not in html
    assert PLAIN not in html.split('id="para-voce-decidir"')[1].split("month-files-detail")[0]
