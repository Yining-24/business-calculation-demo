"""Local-only HTTP interface; no retained uploads or report store."""

import logging
from io import BytesIO
from pathlib import Path

from flask import Flask, Request, jsonify, request, send_file, send_from_directory
from werkzeug.exceptions import HTTPException

from . import DISCLAIMER, VERSION
from .model import ValidationError, report
from .workbooks import MAX_BYTES, export_bytes, parse, sample_bytes

ROOT = Path(__file__).resolve().parents[1]


class MemoryRequest(Request):
    def _get_file_stream(self, *args, **kwargs):
        # Avoid Werkzeug's default disk-spooling threshold for file parts.
        return BytesIO()


def create_app():
    app = Flask(__name__, static_folder=None)
    app.request_class = MemoryRequest
    app.config.update(
        MAX_CONTENT_LENGTH=MAX_BYTES + 65536,
        MAX_FORM_MEMORY_SIZE=MAX_BYTES + 65536,
        MAX_FORM_PARTS=2,
        TRUSTED_HOSTS=["localhost", "127.0.0.1", "[::1]"],
    )

    @app.before_request
    def local_origin():
        if request.method == "POST":
            origin = request.headers.get("Origin")
            if origin and origin != request.host_url.rstrip("/"):
                return jsonify(error="Only requests from this local demo are accepted."), 403
            if request.headers.get("Sec-Fetch-Site") == "cross-site":
                return jsonify(error="Cross-site uploads are not accepted."), 403
            if request.headers.get("X-Demo-Request") != "fictional-only":
                return jsonify(error="Use the demo interface to submit fictional data."), 403
        return None

    @app.after_request
    def headers(response):
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; script-src 'self'; style-src 'self'; "
            "img-src 'self' data:; connect-src 'self'; object-src 'none'; "
            "base-uri 'none'; frame-ancestors 'none'; form-action 'self'"
        )
        return response

    @app.errorhandler(ValidationError)
    def invalid(error):
        return jsonify(error=str(error), issues=error.issues), 422

    @app.errorhandler(HTTPException)
    def http_error(error):
        messages = {413: "Upload exceeds the 4 MiB demo limit.", 400: "Invalid request."}
        return jsonify(
            error=messages.get(error.code, "Request could not be completed.")
        ), error.code

    @app.errorhandler(Exception)
    def unexpected(_error):
        # Do not log exception repr, filenames, workbook contents or environment paths.
        app.logger.error("Demo request failed; workbook content was not logged.")
        return jsonify(error="The workbook could not be processed. Try the fictional sample."), 400

    def download(data, name):
        return send_file(
            BytesIO(data),
            download_name=name,
            as_attachment=True,
            mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )

    def uploaded_orders():
        if set(request.files) != {"file"} or len(request.files.getlist("file")) != 1:
            raise ValidationError(["Choose exactly one XLSX workbook."])
        upload = request.files["file"]
        try:
            if not upload.filename or not upload.filename.lower().endswith(".xlsx"):
                raise ValidationError(["Only .xlsx workbooks are supported."])
            data = upload.read(MAX_BYTES + 1)
            return parse(data)
        finally:
            upload.close()

    @app.get("/api/info")
    def info():
        return jsonify(version=VERSION, disclaimer=DISCLAIMER)

    @app.get("/api/sample")
    def sample():
        return download(sample_bytes(), "fictional-calculation-orders.xlsx")

    @app.get("/api/sample/invalid")
    def invalid_sample():
        return download(sample_bytes(invalid=True), "fictional-calculation-invalid.xlsx")

    @app.get("/api/sample/report")
    def sample_report():
        return jsonify(report(parse(sample_bytes())))

    @app.get("/api/sample/export")
    def sample_export():
        return download(export_bytes(parse(sample_bytes())), "fictional-calculation-results.xlsx")

    @app.post("/api/report")
    def preview():
        return jsonify(report(uploaded_orders()))

    @app.post("/api/export")
    def export():
        # Revalidate the source on export; never trust a browser-calculated report.
        return download(export_bytes(uploaded_orders()), "fictional-calculation-results.xlsx")

    @app.get("/")
    def index():
        folder = ROOT / "web-build" if (ROOT / "web-build/index.html").exists() else ROOT / "web"
        return send_from_directory(folder, "index.html")

    @app.get("/<name>")
    def assets(name):
        if name not in {"app.js", "styles.css"}:
            return jsonify(error="Not found."), 404
        folder = ROOT / "web-build" if (ROOT / "web-build/index.html").exists() else ROOT / "web"
        return send_from_directory(folder, name)

    return app


def run(port=5000):
    # Access logs are unnecessary here; avoid keeping request URLs or filenames.
    logging.getLogger("werkzeug").setLevel(logging.ERROR)
    create_app().run(host="127.0.0.1", port=port, debug=False, use_reloader=False)
