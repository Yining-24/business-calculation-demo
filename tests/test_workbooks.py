"""Every workbook here is newly generated synthetic test input."""

from io import BytesIO
from zipfile import ZipFile

import pytest
from openpyxl import load_workbook

from reporting_demo import DISCLAIMER
from reporting_demo.model import ValidationError, report
from reporting_demo.workbooks import MAX_BYTES, export_bytes, parse, sample_bytes


def modified(change):
    book = load_workbook(BytesIO(sample_bytes()))
    change(book)
    stream = BytesIO()
    book.save(stream)
    book.close()
    return stream.getvalue()


@pytest.mark.parametrize(
    "value", [None, "", "not-a-number", -1, "NaN", "Infinity", True, "1000000000", "0.125"]
)
@pytest.mark.parametrize("column", [4, 5, 6])
def test_invalid_amounts(value, column):
    data = modified(lambda b: setattr(b["DemoOrders"].cell(2, column), "value", value))
    with pytest.raises(ValidationError):
        parse(data)


@pytest.mark.parametrize(
    "change,match",
    [
        (lambda b: setattr(b["DemoOrders"]["A3"], "value", "DEMO-001"), "duplicate"),
        (lambda b: setattr(b["DemoOrders"]["A2"], "value", None), "order_id"),
        (lambda b: setattr(b["DemoOrders"]["B2"], "value", 123), "customer_id"),
        (lambda b: setattr(b["DemoOrders"]["D2"], "value", "=1+2"), "Formula"),
        (lambda b: setattr(b["Notes"]["A6"], "value", "=1+2"), "Formula"),
        (lambda b: setattr(b["Notes"], "sheet_state", "hidden"), "Hidden"),
        (lambda b: b.create_sheet("Extra"), "Only DemoOrders"),
        (lambda b: setattr(b["DemoOrders"]["A1"], "value", "wrong_header"), "Headers"),
        (
            lambda b: setattr(b["DemoOrders"]["B2"], "hyperlink", "https://example.invalid"),
            "External",
        ),
        (lambda b: setattr(b["DemoOrders"].row_dimensions[2], "hidden", True), "Hidden"),
        (lambda b: setattr(b["DemoOrders"]["G2"], "value", "DEMO-EXTRA"), "limit"),
        (lambda b: setattr(b["DemoOrders"]["A1002"], "value", "DEMO-EXTRA"), "limit"),
    ],
)
def test_invalid_structure(change, match):
    with pytest.raises(ValidationError) as error:
        parse(modified(change))
    assert match.lower() in " ".join(error.value.issues).lower()


@pytest.mark.parametrize("data", [b"not an archive", b"", b"x" * (MAX_BYTES + 1)])
def test_malformed_or_oversize(data):
    with pytest.raises(ValidationError):
        parse(data)


def test_invalid_example_is_separate():
    assert len(parse(sample_bytes())) == 4
    with pytest.raises(ValidationError) as error:
        parse(sample_bytes(invalid=True))
    assert "revenue" in error.value.issues[0]


def test_exports_are_safe_literal_text_and_neutral_metadata():
    attack = '=HYPERLINK("https://example.invalid","DEMO")'
    orders = parse(
        modified(
            lambda b: (
                setattr(b["DemoOrders"]["A2"], "value", attack),
                setattr(b["DemoOrders"]["A2"], "data_type", "s"),
            )
        )
    )
    data = export_bytes(orders)
    book = load_workbook(BytesIO(data), data_only=False)
    assert book["Orders"]["A2"].value == attack
    assert book["Orders"]["A2"].data_type == "s"
    assert book["Notes"]["A1"].value == DISCLAIMER
    assert book.properties.creator == "Business Calculation Demo"
    assert not book.defined_names
    for sheet in book:
        assert sheet.sheet_state == "visible"
        for row in sheet:
            for cell in row:
                assert cell.data_type != "f"
                assert cell.comment is None and cell.hyperlink is None
    with ZipFile(BytesIO(data)) as archive:
        assert not any("externalLink" in name or "customXml" in name for name in archive.namelist())
        assert b'TargetMode="External"' not in b"".join(archive.read(n) for n in archive.namelist())


def test_output_actual_cells_and_reproducible_fixtures():
    from pathlib import Path

    for name, data in (
        ("fictional-calculation-orders.xlsx", sample_bytes()),
        ("fictional-calculation-invalid.xlsx", sample_bytes(invalid=True)),
        ("fictional-calculation-results.xlsx", export_bytes(parse(sample_bytes()))),
    ):
        assert (Path("examples") / name).read_bytes() == data
    book = load_workbook(BytesIO(export_bytes(parse(sample_bytes()))))
    assert list(book["Summary"].values)[1] == (26300, 19500, 800, 6000, 22.81, 256)
    assert list(book["Customers"].values)[1] == (
        "Demo Customer A",
        16700,
        12500,
        600,
        3600,
        21.56,
        160,
    )
    assert book["Orders"]["H5"].value == "N/A"
    assert report(parse(sample_bytes()))["warnings"][0]["order_id"] == book["Warnings"]["A2"].value


@pytest.mark.parametrize(
    "change",
    [
        lambda b: b.defined_names.add(
            __import__("openpyxl").workbook.defined_name.DefinedName(
                "DEMO_RANGE", attr_text="DemoOrders!$A$1"
            )
        ),
        lambda b: setattr(
            b["DemoOrders"]["A2"],
            "comment",
            __import__("openpyxl").comments.Comment("Manufactured test note", "Demo author"),
        ),
        lambda b: b["DemoOrders"].merge_cells("A7:B7"),
        lambda b: b.remove(b["DemoOrders"]),
    ],
)
def test_other_unsupported_workbook_features(change):
    with pytest.raises(ValidationError):
        parse(modified(change))


def test_archive_rejects_entity_expansion_and_excessive_parts():
    stream = BytesIO()
    with ZipFile(stream, "w") as archive:
        for i in range(201):
            archive.writestr(f"demo-{i}.txt", "Synthetic only")
    with pytest.raises(ValidationError):
        parse(stream.getvalue())
    stream = BytesIO()
    with ZipFile(stream, "w") as archive:
        archive.writestr("workbook.xml", '<!DOCTYPE a [<!ENTITY demo "fictional">]><a>&demo;</a>')
    with pytest.raises(ValidationError):
        parse(stream.getvalue())
