"""Synthetic arithmetic cases, independent expected numbers."""

import json
from decimal import Decimal
from pathlib import Path

import pytest

from reporting_demo.model import Order, report
from reporting_demo.workbooks import parse, sample_bytes


def test_complete_worked_example():
    expected = json.loads(Path("examples/expected.json").read_text())
    result = report(parse(sample_bytes()))
    for key in ("summary", "groups", "warnings"):
        assert result[key] == expected[key]
    for key, field in (
        ("order_profits", "profit"),
        ("order_margins", "margin_percent"),
        ("order_commissions", "commission"),
    ):
        assert [row[field] for row in result["orders"]] == expected[key]
    assert result["summary"]["commission"] != "240.00"


@pytest.mark.parametrize(
    "profit,expected", [("0.12", "0.00"), ("0.13", "0.01"), ("0.37", "0.01"), ("0.38", "0.02")]
)
def test_rounding_boundaries(profit, expected):
    row = Order(
        "DEMO-ROUND", "Demo Customer R", "Demo Staff R", Decimal(profit), Decimal("0"), Decimal("0")
    )
    assert report([row])["summary"]["commission"] == expected


def test_half_up_tie_directly_and_round_before_summing():
    # 0.125 * .04 = .005 is an exact tie at the model level.
    # Workbook inputs are limited to cents, so the parser rejects 0.125.
    row = Order(
        "DEMO-TIE", "Demo Customer R", "Demo Staff R", Decimal("0.125"), Decimal("0"), Decimal("0")
    )
    assert report([row])["summary"]["commission"] == "0.01"
    row = Order(
        "DEMO-ROUND", "Demo Customer R", "Demo Staff R", Decimal("0.13"), Decimal("0"), Decimal("0")
    )
    assert report([row, row])["summary"]["commission"] == "0.02"


def test_zero_revenue_loss_is_valid_with_undefined_margin():
    row = Order(
        "DEMO-ZERO", "Demo Customer Z", "Demo Staff Z", Decimal("0"), Decimal("10"), Decimal("2")
    )
    result = report([row])
    assert result["summary"]["profit"] == "-12.00"
    assert result["summary"]["margin_percent"] is None
    assert result["summary"]["commission"] == "0.00"
    assert len(result["warnings"]) == 1
