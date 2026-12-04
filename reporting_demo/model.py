"""The entire invented model, independent of any operational system."""

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

RATE = Decimal("0.04")  # Fabricated demonstration constant; no external configuration.
CENT = Decimal("0.01")
ZERO = Decimal("0.00")
HEADERS = ("order_id", "customer_id", "staff_id", "revenue", "direct_cost", "processing_cost")


class ValidationError(ValueError):
    def __init__(self, issues):
        self.issues = issues
        super().__init__("The fictional workbook needs corrections.")


@dataclass(frozen=True)
class Order:
    order_id: str
    customer_id: str
    staff_id: str
    revenue: Decimal
    direct_cost: Decimal
    processing_cost: Decimal


def money(value):
    return format(value.quantize(CENT, rounding=ROUND_HALF_UP), ".2f")


def margin(profit, revenue):
    return money(profit / revenue * 100) if revenue > 0 else None


def totals(rows):
    revenue = sum((r.revenue for r in rows), ZERO)
    direct = sum((r.direct_cost for r in rows), ZERO)
    processing = sum((r.processing_cost for r in rows), ZERO)
    profit = revenue - direct - processing
    commission = sum(
        (
            (max(r.revenue - r.direct_cost - r.processing_cost, ZERO) * RATE).quantize(
                CENT, rounding=ROUND_HALF_UP
            )
            for r in rows
        ),
        ZERO,
    )
    return {
        "revenue": money(revenue),
        "direct_cost": money(direct),
        "processing_cost": money(processing),
        "profit": money(profit),
        "margin_percent": margin(profit, revenue),
        "commission": money(commission),
        "order_count": len(rows),
    }


def report(orders):
    warnings = [
        {"order_id": r.order_id, "message": "Margin is N/A because revenue is zero."}
        for r in orders
        if r.revenue == 0
    ]
    groups = {}
    for field, label in (("customer_id", "customers"), ("staff_id", "staff")):
        buckets = {}
        for order in orders:
            buckets.setdefault(getattr(order, field), []).append(order)
        groups[label] = [{"name": name, **totals(rows)} for name, rows in buckets.items()]
    return {
        "summary": totals(orders),
        "groups": groups,
        "warnings": warnings,
        "orders": [
            {
                "order_id": o.order_id,
                "customer_id": o.customer_id,
                "staff_id": o.staff_id,
                **totals([o]),
            }
            for o in orders
        ],
    }
