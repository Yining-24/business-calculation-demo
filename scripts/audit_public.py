"""Publication guardrail. Private patterns stay in an external file, never in output."""

import argparse
import re
import subprocess
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

from defusedxml import ElementTree as SafeET
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
ALLOWED_PART = re.compile(
    r"(?:\[Content_Types\]\.xml|_rels/\.rels|docProps/(?:app|core)\.xml|"
    r"xl/(?:workbook\.xml|_rels/workbook\.xml\.rels|styles\.xml|theme/theme1\.xml|"
    r"worksheets/sheet\d+\.xml))\Z"
)
SECRET_PATTERNS = [
    rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----",
    rb"gh[pousr]_[A-Za-z0-9]{30,}",
    rb"github_pat_[A-Za-z0-9_]{30,}",
    rb"AKIA[0-9A-Z]{16}",
    rb"https?://[^/\s:]+:[^/\s@]+@",
]


def scan(data, label, private_patterns):
    for pattern in SECRET_PATTERNS:
        if re.search(pattern, data):
            raise AssertionError(f"Potential credential detected in {label}; inspect privately.")
    for pattern in private_patterns:
        if pattern.lower() in data.lower():
            raise AssertionError(f"Private content match in {label}; inspect privately.")


def inspect_xlsx(data, label, private_patterns):
    with ZipFile(BytesIO(data)) as archive:
        for name in archive.namelist():
            assert ALLOWED_PART.fullmatch(name), f"Unexpected XLSX part in {label}"
            payload = archive.read(name)
            scan(payload, label, private_patterns)
            xml = SafeET.fromstring(payload)
            for node in xml.iter():
                assert node.tag.rsplit("}", 1)[-1] not in {"f", "definedName", "hyperlink"}
                assert node.get("TargetMode") != "External"
    book = load_workbook(BytesIO(data), data_only=False)
    assert book.properties.creator == "Business Calculation Demo"
    assert book.properties.lastModifiedBy == "Business Calculation Demo"
    assert book.properties.created.year == 2000 and book.properties.modified.year == 2000
    assert "all data and business rules are invented" in book["Notes"]["A1"].value
    assert not book.defined_names and not book.custom_doc_props
    for sheet in book:
        assert sheet.sheet_state == "visible"
        for row in sheet:
            for cell in row:
                assert cell.comment is None and cell.hyperlink is None and cell.data_type != "f"
    book.close()


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, stderr=subprocess.DEVNULL)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--private-pattern-file", type=Path)
    args = parser.parse_args()
    patterns = []
    if args.private_pattern_file:
        assert not args.private_pattern_file.resolve().is_relative_to(ROOT), (
            "Keep private patterns outside this repository."
        )
        patterns = [p for p in args.private_pattern_file.read_bytes().splitlines() if p.strip()]
    allowlist = (ROOT / "public-files.txt").read_text().splitlines()
    assert len(allowlist) == len(set(allowlist))
    for name in allowlist:
        path = ROOT / name
        assert path.is_file() and not path.is_symlink(), f"Missing/unsafe publication file: {name}"
        data = path.read_bytes()
        scan(data, name, patterns)
        if path.suffix == ".xlsx":
            inspect_xlsx(data, name, patterns)
    excluded_dirs = {
        ".git",
        "node_modules",
        ".venv",
        "__pycache__",
        ".pytest_cache",
        ".ruff_cache",
        "web-build",
    }
    extra = [
        str(p.relative_to(ROOT))
        for p in ROOT.rglob("*")
        if p.is_file()
        and not set(p.relative_to(ROOT).parts) & excluded_dirs
        and str(p.relative_to(ROOT)) not in allowlist
    ]
    assert not extra, f"Unreviewed files outside the publication allowlist: {extra}"
    built = ROOT / "web-build"
    if built.exists():
        assert {p.name for p in built.iterdir()} == {"app.js", "styles.css", "index.html"}
        for path in built.iterdir():
            scan(path.read_bytes(), f"build/{path.name}", patterns)
    if (ROOT / ".git").exists():
        tracked = set(git("ls-files", "-z").decode().rstrip("\0").split("\0")) - {""}
        assert tracked <= set(allowlist), "Tracked files exceed publication allowlist."
        objects = (
            git("cat-file", "--batch-all-objects", "--batch-check=%(objectname) %(objecttype)")
            .decode()
            .splitlines()
        )
        for item in objects:
            sha, kind = item.split()
            data = git("cat-file", kind, sha)
            scan(data, f"Git {kind} object", patterns)
            if kind == "blob" and data.startswith(b"PK\x03\x04"):
                inspect_xlsx(data, "Git workbook object", patterns)
            if kind == "commit":
                for line in data.splitlines():
                    if line.startswith((b"author ", b"committer ")):
                        assert (
                            b"@users.noreply.github.com>" in line
                            or b"<daisyhu2024@outlook.com>" in line
                            or line.startswith(b"committer GitHub <noreply@github.com>")
                        ), "Review commit contact metadata privately."
        print(f"Inspected {len(objects)} local Git objects, including unreachable objects.")
    print(
        f"PASS: {len(allowlist)} allowlisted files, XLSX internals, optional build, generic secret scan."
    )
    print("Complete a manual semantic review and confirm publication rights before publishing.")


if __name__ == "__main__":
    main()
