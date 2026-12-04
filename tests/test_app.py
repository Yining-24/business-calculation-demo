"""HTTP upload → validation → download, using synthetic files only."""

from io import BytesIO

import pytest
from openpyxl import load_workbook

from reporting_demo.app import create_app
from reporting_demo.workbooks import MAX_BYTES, sample_bytes


@pytest.fixture
def client():
    return create_app().test_client()


def post(client, route, data=None, filename="fictional.xlsx", **kwargs):
    return client.post(
        route,
        data={"file": (BytesIO(data if data is not None else sample_bytes()), filename)},
        headers={"X-Demo-Request": "fictional-only", **kwargs},
    )


def test_full_upload_download(client):
    assert client.get("/").status_code == 200
    assert client.get("/api/info").json["version"] == "0.1.0-demo"
    sample = client.get("/api/sample")
    preview = post(client, "/api/report", sample.data)
    assert preview.status_code == 200
    assert preview.json == client.get("/api/sample/report").json
    assert preview.json["summary"]["commission"] == "256.00"
    download = post(client, "/api/export", sample.data)
    assert download.status_code == 200
    assert download.headers["Cache-Control"] == "no-store"
    assert "fictional-calculation-results.xlsx" in download.headers["Content-Disposition"]
    book = load_workbook(BytesIO(download.data))
    assert book["Summary"]["F2"].value == 256
    assert "invented" in book["Notes"]["A1"].value
    assert client.get("/api/sample/export").data == download.data


@pytest.mark.parametrize("route", ["/api/report", "/api/export"])
def test_export_and_preview_reject_invalid_input(client, route):
    response = post(client, route, sample_bytes(invalid=True))
    assert response.status_code == 422
    assert "revenue" in response.json["issues"][0]


def test_unsupported_oversized_and_missing(client):
    assert post(client, "/api/report", filename="fictional.xls").status_code == 422
    assert post(client, "/api/report", b"bad zip").status_code == 422
    assert post(client, "/api/report", b"x" * (MAX_BYTES + 1)).status_code == 422
    assert post(client, "/api/report", b"x" * (MAX_BYTES + 100000)).status_code == 413
    assert (
        client.post("/api/report", headers={"X-Demo-Request": "fictional-only"}).status_code == 422
    )


def test_local_origin_and_host_restrictions(client):
    assert post(client, "/api/report", Origin="https://example.invalid").status_code == 403
    assert post(client, "/api/report", Origin="http://localhost").status_code == 200
    assert client.post("/api/report").status_code == 403
    assert client.get("/", headers={"Host": "example.invalid"}).status_code == 400
    assert client.get("/README.md").status_code == 404
    assert (
        client.get("/api/info").headers["Content-Security-Policy"].startswith("default-src 'self'")
    )


def test_file_stream_is_memory_only():
    app = create_app()
    stream = app.request_class.from_values()._get_file_stream()
    assert isinstance(stream, BytesIO)
