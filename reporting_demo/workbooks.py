"""Bounded XLSX input and newly constructed, inert XLSX output."""

from datetime import datetime
from decimal import Decimal, InvalidOperation
from io import BytesIO
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from defusedxml import ElementTree as SafeET
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from . import DISCLAIMER
from .model import HEADERS, Order, ValidationError, report

MAX_BYTES = 4 * 1024 * 1024
MAX_ROWS = 1000
MAX_AMOUNT = Decimal("999999999.99")
SAMPLE = (
    ("DEMO-001", "Demo Customer A", "Demo Staff 01", "12500.00", "8000.00", "500.00"),
    ("DEMO-002", "Demo Customer B", "Demo Staff 02", "9600.00", "7000.00", "200.00"),
    ("DEMO-003", "Demo Customer A", "Demo Staff 01", "4200.00", "4500.00", "100.00"),
    ("DEMO-004", "Demo Customer C", "Demo Staff 02", "0.00", "0.00", "0.00"),
)


def fail(message):
    raise ValidationError([message])


def preflight(data):
    if len(data) > MAX_BYTES:
        fail("Workbook must be at most 4 MiB.")
    try:
        with ZipFile(BytesIO(data)) as archive:
            entries = archive.infolist()
            names = [i.filename for i in entries]
            if len(entries) > 200 or len(set(names)) != len(names):
                fail("Workbook archive has too many or duplicate parts.")
            if sum(i.file_size for i in entries) > 32 * 1024 * 1024:
                fail("Expanded workbook exceeds the demo limit.")
            for entry in entries:
                if entry.file_size > 8 * 1024 * 1024:
                    fail("A workbook part exceeds the demo limit.")
                name = entry.filename.lower()
                if any(
                    s in name
                    for s in (
                        "vbaproject",
                        "externallinks/",
                        "embeddings/",
                        "connections.xml",
                        "pivotcache",
                        "customxml/",
                        "comments",
                        "threadedcomments",
                    )
                ):
                    fail("Use a simple workbook without macros, links, comments, or embedded data.")
                if name.endswith((".xml", ".rels")):
                    root = SafeET.fromstring(archive.read(entry))
                    cells = 0
                    for element in root.iter():
                        tag = element.tag.rsplit("}", 1)[-1]
                        if tag == "f":
                            fail("Formula cells are not supported; upload literal values only.")
                        if tag == "Relationship" and element.get("TargetMode") == "External":
                            fail("External workbook relationships are not supported.")
                        if tag == "c":
                            cells += 1
                    if cells > 6500:
                        fail("Workbook has too many cells for this demo.")
    except ValidationError:
        raise
    except Exception:
        fail("Could not read the XLSX archive. Use a valid, unencrypted sample workbook.")


def parse(data):
    preflight(data)
    try:
        workbook = load_workbook(BytesIO(data), data_only=False, keep_links=False)
    except Exception:
        fail("Could not read the workbook. Use a valid, unencrypted XLSX file.")
    try:
        if "DemoOrders" not in workbook.sheetnames:
            fail("Required sheet DemoOrders is missing.")
        if set(workbook.sheetnames) - {"DemoOrders", "Notes"}:
            fail("Only DemoOrders and the optional Notes sheet are accepted.")
        if workbook.defined_names:
            fail("Defined names are not supported in this simple demo.")
        for sheet in workbook:
            if sheet.sheet_state != "visible":
                fail("Hidden sheets are not supported.")
            limit = MAX_ROWS + 1 if sheet.title == "DemoOrders" else 30
            if sheet.max_row > limit or sheet.max_column > 6:
                fail("Workbook exceeds the row or column limit; use the sample schema.")
            if sheet.merged_cells or sheet.tables:
                fail("Use plain cells without merged ranges or tables.")
            if any(d.hidden for d in sheet.row_dimensions.values()) or any(
                d.hidden for d in sheet.column_dimensions.values()
            ):
                fail("Hidden rows and columns are not supported.")
            for row in sheet:
                for cell in row:
                    if cell.data_type == "f" or cell.hyperlink:
                        fail("Formula cells and hyperlinks are not supported.")
        sheet = workbook["DemoOrders"]
        if tuple(c.value for c in sheet[1]) != HEADERS:
            fail("Headers must exactly match the six columns in the sample workbook.")
        issues, orders, seen = [], [], set()
        for row_index, cells in enumerate(sheet.iter_rows(min_row=2), start=2):
            values = [c.value for c in cells]
            if all(v is None for v in values):
                continue
            row_issues, identifiers, amounts = [], [], []
            for column, value in zip(HEADERS[:3], values[:3], strict=True):
                if not isinstance(value, str) or not value.strip() or len(value) > 80:
                    row_issues.append(f"Row {row_index}: {column} requires text (1–80 characters).")
                else:
                    identifiers.append(value.strip())
            if identifiers and len(identifiers) == 3:
                if identifiers[0] in seen:
                    row_issues.append(f"Row {row_index}: duplicate order_id.")
                seen.add(identifiers[0])
            for column, value in zip(HEADERS[3:], values[3:], strict=True):
                try:
                    if value is None or isinstance(value, bool):
                        raise ValueError
                    amount = Decimal(str(value).strip())
                    if not amount.is_finite() or not 0 <= amount <= MAX_AMOUNT:
                        raise ValueError
                    if amount != amount.quantize(Decimal("0.01")):
                        raise ValueError
                    amounts.append(amount)
                except (InvalidOperation, ValueError):
                    row_issues.append(
                        f"Row {row_index}: {column} requires a nonnegative amount, "
                        "at most 999999999.99, with no more than two decimal places."
                    )
            issues.extend(row_issues)
            if not row_issues:
                orders.append(Order(*identifiers, *amounts))
        if issues:
            raise ValidationError(issues[:50])
        if not orders:
            fail("Add at least one fictional order.")
        return orders
    finally:
        workbook.close()


def append(sheet, values):
    # Force all text to inline strings: even '=...' and URLs remain inert, literal text.
    row = sheet.max_row + 1 if sheet.cell(1, 1).value is not None else 1
    for column, value in enumerate(values, start=1):
        cell = sheet.cell(row, column, value)
        if isinstance(value, str):
            cell.data_type = "s"


def new_workbook():
    book = Workbook()
    book.remove(book.active)
    book.properties.creator = "Business Calculation Demo"
    book.properties.lastModifiedBy = "Business Calculation Demo"
    book.properties.title = "Fictional demonstration"
    book.properties.description = DISCLAIMER
    book.properties.created = datetime(2000, 1, 1)
    book.properties.modified = datetime(2000, 1, 1)
    return book


def notes(book):
    sheet = book.create_sheet("Notes")
    append(sheet, [DISCLAIMER])
    append(sheet, ["Currency: demo currency units (DCU)."])
    append(sheet, ["Invented commission: 4% of each order's positive profit; round each to cents."])
    append(sheet, ["Undefined margins are shown as N/A. All examples are synthetic from scratch."])
    append(sheet, ["Only use fictional data in this local demonstration."])


def save(book):
    for sheet in book:
        sheet.freeze_panes = "A2"
        if sheet.title == "Notes":
            sheet["A1"].alignment = Alignment(wrap_text=True, vertical="center")
            sheet.row_dimensions[1].height = 50
        for cell in sheet[1]:
            cell.font = Font(color="FFFFFF", bold=True)
            cell.fill = PatternFill("solid", fgColor="243A37")
        for column in range(1, sheet.max_column + 1):
            sheet.column_dimensions[get_column_letter(column)].width = (
                110 if sheet.title == "Notes" else 24
            )
    stream = BytesIO()
    book.save(stream)
    book.close()
    # Normalize ZIP and document timestamps so published synthetic fixtures regenerate exactly.
    normalized = BytesIO()
    with ZipFile(stream) as source, ZipFile(normalized, "w", compression=ZIP_DEFLATED) as target:
        for name in sorted(source.namelist()):
            payload = source.read(name)
            if name == "docProps/core.xml":
                import re

                payload = re.sub(
                    rb"(<dcterms:modified[^>]*>)[^<]*(</dcterms:modified>)",
                    rb"\g<1>2000-01-01T00:00:00Z\g<2>",
                    payload,
                )
            info = ZipInfo(name, date_time=(2000, 1, 1, 0, 0, 0))
            info.compress_type = ZIP_DEFLATED
            target.writestr(info, payload)
    return normalized.getvalue()


def sample_bytes(invalid=False):
    book = new_workbook()
    sheet = book.create_sheet("DemoOrders")
    append(sheet, HEADERS)
    if invalid:
        append(sheet, ["DEMO-INVALID", "Demo Customer X", "Demo Staff 00", None, "20.00", "0.00"])
    else:
        for row in SAMPLE:
            append(sheet, row)
    notes(book)
    return save(book)


def export_bytes(orders):
    result = report(orders)
    book = new_workbook()
    notes(book)
    fields = ["revenue", "direct_cost", "processing_cost", "profit", "margin_percent", "commission"]
    for name, rows, identifiers in (
        ("Orders", result["orders"], ["order_id", "customer_id", "staff_id"]),
        ("Customers", result["groups"]["customers"], ["name"]),
        ("Staff", result["groups"]["staff"], ["name"]),
        ("Summary", [result["summary"]], []),
    ):
        sheet = book.create_sheet(name)
        append(sheet, identifiers + fields)
        for row in rows:
            values = [row[k] for k in identifiers]
            for key in fields:
                value = row[key]
                values.append("N/A" if value is None else Decimal(value))
            append(sheet, values)
            for cell in sheet[sheet.max_row][len(identifiers) :]:
                if cell.data_type == "n":
                    cell.number_format = (
                        '0.00"%"'
                        if fields[cell.column - len(identifiers) - 1] == "margin_percent"
                        else "#,##0.00"
                    )
    sheet = book.create_sheet("Warnings")
    append(sheet, ["order_id", "warning"])
    for warning in result["warnings"]:
        append(sheet, [warning["order_id"], warning["message"]])
    return save(book)
