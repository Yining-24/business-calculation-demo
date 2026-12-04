"""Build only invented examples, never read an existing business workbook."""

import json
from pathlib import Path

from reporting_demo.model import report
from reporting_demo.workbooks import export_bytes, parse, sample_bytes

ROOT = Path(__file__).resolve().parents[1]


def main():
    expected = json.loads((ROOT / "examples/expected.json").read_text())
    data = sample_bytes()
    orders = parse(data)
    result = report(orders)
    # Hand-authored arithmetic oracle, independent of generation/calculation code.
    for key in ("summary", "groups", "warnings"):
        assert result[key] == expected[key], key
    for key, field in (
        ("order_profits", "profit"),
        ("order_margins", "margin_percent"),
        ("order_commissions", "commission"),
    ):
        assert [row[field] for row in result["orders"]] == expected[key]
    for name, content in (
        ("fictional-calculation-orders.xlsx", data),
        ("fictional-calculation-invalid.xlsx", sample_bytes(invalid=True)),
        ("fictional-calculation-results.xlsx", export_bytes(orders)),
    ):
        (ROOT / "examples" / name).write_bytes(content)
    print("Generated three synthetic workbooks; checked against hand-authored expected.json.")


if __name__ == "__main__":
    main()
